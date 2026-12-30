
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.career_roadmap import LEARNING_CONTENT, ROLE_SKILLS
from src.job_matching import clean_text, normalize_skill

# --------------------------------------------------
# ROLE KEYWORDS FOR LIVE JOB MATCHING
# --------------------------------------------------

ROLE_KEYWORDS = {
    "data analyst": [
        "data analyst",
        "data analytics",
        "reporting analyst",
        "business data analyst",
        "business systems analyst",
        "mis analyst",
        "data analysis",
    ],
    "data scientist": [
        "data scientist",
        "data science",
        "applied scientist",
    ],
    "data engineer": [
        "data engineer",
        "data engineering",
        "etl developer",
    ],
    "business analyst": [
        "business analyst",
        "business analysis",
        "business systems analyst",
        "process analyst",
    ],
    "machine learning engineer": [
        "machine learning engineer",
        "ml engineer",
    ],
    "ai engineer": [
        "ai engineer",
        "artificial intelligence engineer",
        "generative ai engineer",
        "llm engineer",
    ],
    "python developer": [
        "python developer",
        "python engineer",
        "python programmer",
        "python backend developer",
        "python automation engineer",
    ],
    "sql developer": [
        "sql developer",
        "database developer",
        "database engineer",
    ],
    "power bi developer": [
        "power bi developer",
        "powerbi developer",
        "bi developer",
    ],
    "bi analyst": [
        "bi analyst",
        "business intelligence analyst",
    ],
    "software developer": [
        "software developer",
        "software engineer",
        "application developer",
        "full stack developer",
    ],
    "cloud data engineer": [
        "cloud data engineer",
        "aws data engineer",
    ],
    "iot engineer": [
        "iot engineer",
        "iot developer",
    ],
    "embedded systems engineer": [
        "embedded systems engineer",
        "embedded software engineer",
        "firmware engineer",
    ],
    "vlsi design engineer": [
        "vlsi design engineer",
        "rtl design engineer",
        "asic design engineer",
        "physical design engineer",
    ],
}


# --------------------------------------------------
# SKILL EXTRACTION
# --------------------------------------------------

SKILL_DICTIONARY = sorted(
    {
        skill
        for skills in ROLE_SKILLS.values()
        for skill in skills
    }
    | set(LEARNING_CONTENT.keys())
    | {
        "power bi",
        "excel",
        "power query",
        "tableau",
        "pandas",
        "numpy",
        "scikit-learn",
        "tensorflow",
        "pytorch",
        "mongodb",
        "postgresql",
        "javascript",
        "react",
        "html",
        "css",
        "git",
        "github",
        "rest api",
        "api",
        "kubernetes",
        "jenkins",
        "verilog",
        "vhdl",
        "matlab",
        "linux",
        "communication protocols",
    },
    key=len,
    reverse=True,
)


def extract_live_skills(text):
    """Extract known technical skills from a live job description."""

    text = clean_text(text)
    found_skills = set()

    for skill in SKILL_DICTIONARY:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text):
            found_skills.add(normalize_skill(skill))

    return sorted(found_skills)


# --------------------------------------------------
# PREPARE ADZUNA DATA
# --------------------------------------------------

def prepare_live_jobs(live_jobs):
    """Convert Adzuna records into a consistent DataFrame."""

    if live_jobs is None:
        return pd.DataFrame()

    if isinstance(live_jobs, pd.DataFrame):
        jobs = live_jobs.copy()
    else:
        jobs = pd.DataFrame(live_jobs)

    if jobs.empty:
        return pd.DataFrame()

    column_mapping = {
        "company": "company_name",
        "description": "job_description",
        "created": "job_uploaded",
        "redirect_url": "job_url",
    }

    for old_name, new_name in column_mapping.items():
        if old_name in jobs.columns and new_name not in jobs.columns:
            jobs[new_name] = jobs[old_name]

    required_columns = [
        "job_id",
        "title",
        "company_name",
        "location",
        "job_description",
        "job_uploaded",
        "minimum_salary",
        "maximum_salary",
        "job_url",
    ]

    for column in required_columns:
        if column not in jobs.columns:
            jobs[column] = ""

    text_columns = [
        "job_id",
        "title",
        "company_name",
        "location",
        "job_description",
    ]

    for column in text_columns:
        jobs[column] = jobs[column].fillna("").astype(str)

    jobs["title"] = jobs["title"].str.strip()
    jobs = jobs[jobs["title"] != ""].copy()

    jobs["tags_and_skills"] = jobs["job_description"].apply(
        lambda description: ", ".join(
            extract_live_skills(description)
        )
    )

    jobs["experience"] = ""

    jobs["job_text"] = (
        jobs["title"]
        + " "
        + jobs["tags_and_skills"]
        + " "
        + jobs["job_description"]
    ).apply(clean_text)

    jobs = jobs.drop_duplicates(
        subset=["job_id"],
        keep="first",
    )

    return jobs.reset_index(drop=True)


# --------------------------------------------------
# ROLE RELEVANCE
# --------------------------------------------------

def calculate_live_role_score(title, description, preferred_role):
    """Score how closely a live job relates to the selected role."""

    role = clean_text(preferred_role)
    title = clean_text(title)
    description = clean_text(description)

    keywords = ROLE_KEYWORDS.get(role, [role])

    title_match = any(
        keyword in title for keyword in keywords
    )

    if title_match:
        return 100.0

    # Related analyst titles can be relevant to Data Analyst.
    if role == "data analyst" and (
        "analyst" in title or "analytics" in title
    ):
        return 65.0

    # Description-based evidence is weaker than title evidence.
    description_hits = sum(
        1 for keyword in keywords
        if keyword in description
    )

    if description_hits >= 2:
        return 55.0

    if description_hits == 1:
        return 30.0

    return 0.0


# --------------------------------------------------
# LIVE AI RECOMMENDATIONS
# --------------------------------------------------

def recommend_live_jobs(live_jobs, user_skills, preferred_role):
    """
    Rank live jobs using role relevance, skill overlap,
    role-required skills and TF-IDF text similarity.
    """

    jobs = prepare_live_jobs(live_jobs)

    if jobs.empty:
        return jobs

    role = clean_text(preferred_role)

    if role not in ROLE_SKILLS:
        raise ValueError(
            f"Unsupported role: {preferred_role}. "
            f"Supported roles: {', '.join(ROLE_SKILLS.keys())}"
        )

    user_skill_set = {
        normalize_skill(skill)
        for skill in user_skills
        if str(skill).strip()
    }

    if not user_skill_set:
        raise ValueError("Please provide at least one skill.")

    role_skill_set = {
        normalize_skill(skill)
        for skill in ROLE_SKILLS[role]
    }

    # Extract skills from the complete job text.
    jobs["extracted_skills"] = jobs["job_text"].apply(
        extract_live_skills
    )

    role_scores = []
    user_skill_scores = []
    role_skill_scores = []
    role_skill_counts = []
    user_skill_counts = []

    for _, job in jobs.iterrows():
        title = job["title"]
        description = job["job_description"]
        job_skills = set(job["extracted_skills"])

        role_score = calculate_live_role_score(
            title,
            description,
            role,
        )

        matched_user_skills = user_skill_set.intersection(job_skills)
        matched_role_skills = role_skill_set.intersection(job_skills)

        user_score = (
            len(matched_user_skills) / len(user_skill_set) * 100
        )

        role_score_from_skills = (
            len(matched_role_skills) / len(role_skill_set) * 100
        )

        role_scores.append(role_score)
        user_skill_scores.append(user_score)
        role_skill_scores.append(role_score_from_skills)
        role_skill_counts.append(len(matched_role_skills))
        user_skill_counts.append(len(matched_user_skills))

    # TF-IDF similarity between user profile and job descriptions.
    user_profile = " ".join(sorted(user_skill_set)) + " " + role

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=30000,
        )

        job_vectors = vectorizer.fit_transform(jobs["job_text"])
        user_vector = vectorizer.transform([user_profile])

        text_scores = (
            cosine_similarity(user_vector, job_vectors).flatten() * 100
        )

    except ValueError:
        text_scores = [0.0] * len(jobs)

    jobs["Role_Relevance_Score"] = role_scores
    jobs["Skill_Match_Score"] = user_skill_scores
    jobs["Role_Skill_Coverage_Score"] = role_skill_scores
    jobs["Text_Similarity_Score"] = text_scores

    jobs["Match_Score"] = (
        0.35 * jobs["Role_Relevance_Score"]
        + 0.35 * jobs["Skill_Match_Score"]
        + 0.20 * jobs["Role_Skill_Coverage_Score"]
        + 0.10 * jobs["Text_Similarity_Score"]
    ).round(2)

    # Avoid recommending unrelated jobs just because they
    # contain one common technical skill.
    title_relevant = jobs["Role_Relevance_Score"] >= 65

    skill_relevant = (
        (jobs["Role_Relevance_Score"] >= 30)
        & (jobs["Role_Skill_Coverage_Score"] >= 20)
        & (jobs["Skill_Match_Score"] >= 20)
        & (jobs["Match_Score"] >= 20)
    )

    jobs = jobs[title_relevant | skill_relevant].copy()

    jobs = jobs.sort_values(
        by="Match_Score",
        ascending=False,
    ).reset_index(drop=True)

    print(f"\nLive jobs received: {len(prepare_live_jobs(live_jobs))}")
    print(f"Relevant jobs for {preferred_role}: {len(jobs)}")

    return jobs
