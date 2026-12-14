
import os
import json
import re

import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
# CONFIGURATION
# ============================================================

DATA_PATH = "data/processed/jobs_cleaned.csv"
PROFILE_PATH = "config/user_profile.json"
OUTPUT_PATH = "outputs/job_recommendations.csv"

MAX_JOBS = 50000
TOP_N = 10


# Role-specific job title patterns.
# Word boundaries prevent false matches such as "MIOT" for "IoT".
ROLE_TITLE_PATTERNS = {
    "data analyst": [
        r"\bdata analyst\b", r"\bdata analytics\b"
    ],
    "data scientist": [
        r"\bdata scientist\b", r"\bdata science\b"
    ],
    "data engineer": [
        r"\bdata engineer\b", r"\bdata engineering\b"
    ],
    "business analyst": [
        r"\bbusiness analyst\b", r"\bbusiness analysis\b"
    ],
    "machine learning engineer": [
        r"\bmachine learning engineer\b", r"\bml engineer\b"
    ],
    "ai engineer": [
        r"\bai engineer\b", r"\bartificial intelligence engineer\b",
        r"\bgenerative ai engineer\b", r"\bllm engineer\b"
    ],
    "python developer": [
        r"\bpython developer\b", r"\bpython programmer\b",
        r"\bpython engineer\b"
    ],
    "sql developer": [
        r"\bsql developer\b", r"\bdatabase developer\b",
        r"\bsql programmer\b"
    ],
    "power bi developer": [
        r"\bpower\s*bi\b", r"\bpower-bi\b", r"\bpowerbi\b"
    ],
    "bi analyst": [
        r"\bbi analyst\b", r"\bbusiness intelligence analyst\b"
    ],
    "software developer": [
        r"\bsoftware developer\b", r"\bsoftware engineer\b",
        r"\bapplication developer\b"
    ],
    "cloud data engineer": [
        r"\bcloud data engineer\b", r"\baws data engineer\b",
        r"\bazure data engineer\b", r"\bgcp data engineer\b"
    ],
    "iot engineer": [
        r"\biot engineer\b", r"\biot developer\b",
        r"\binternet of things\b"
    ],
    "embedded systems engineer": [
        r"\bembedded systems?\b", r"\bembedded software\b",
        r"\bembedded hardware\b", r"\bfirmware engineer\b"
    ],
    "vlsi design engineer": [
        r"\bvlsi\b", r"\brtl design\b", r"\basic design\b",
        r"\bfpga\b", r"\bphysical design\b",
        r"\bchip design\b", r"\bsemiconductor design\b"
    ]
}


def calculate_role_relevance(title, preferred_role):
    """Return 100 when a job title matches the selected role."""

    role = clean_text(preferred_role)
    patterns = ROLE_TITLE_PATTERNS.get(role, [])

    title = clean_text(title)

    return 100.0 if any(
        re.search(pattern, title)
        for pattern in patterns
    ) else 0.0



# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):
    """Remove HTML tags and clean text."""

    if pd.isna(text):
        return ""

    text = str(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip().lower()


def normalize_skill(skill):
    """Normalize common skill names."""

    skill = clean_text(skill)

    aliases = {
        "powerbi": "power bi",
        "power-bi": "power bi",
        "ms excel": "excel",
        "microsoft excel": "excel",
        "machine-learning": "machine learning",
        "ml": "machine learning",
        "artificial intelligence": "ai",
        "structured query language": "sql",
        "python programming": "python",
        "amazon web services": "aws"
    }

    return aliases.get(skill, skill)


# ============================================================
# LOAD USER PROFILE
# ============================================================

def load_user_profile():
    """Load user skills and preferred role from JSON."""

    if not os.path.exists(PROFILE_PATH):
        raise FileNotFoundError(
            f"User profile not found: {PROFILE_PATH}"
        )

    with open(PROFILE_PATH, "r", encoding="utf-8") as file:
        profile = json.load(file)

    user_skills = profile.get("skills", [])
    preferred_role = profile.get("preferred_role", "")

    if not user_skills:
        raise ValueError(
            "No skills found in user_profile.json"
        )

    if not preferred_role:
        raise ValueError(
            "Preferred role is missing in user_profile.json"
        )

    user_skills = [
        normalize_skill(skill)
        for skill in user_skills
    ]

    preferred_role = clean_text(preferred_role)

    print("\nUser profile loaded:")
    print("Skills:", ", ".join(user_skills))
    print("Preferred role:", preferred_role)

    return user_skills, preferred_role


# ============================================================
# LOAD JOB DATA
# ============================================================

def load_job_data():
    """Load and prepare job dataset."""

    print("Loading job dataset...")

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Job dataset not found: {DATA_PATH}"
        )

    jobs = pd.read_csv(
        DATA_PATH,
        nrows=MAX_JOBS,
        low_memory=False
    )

    print(f"Jobs loaded: {len(jobs)}")

    # Remove duplicate jobs
    if "job_id" in jobs.columns:
        jobs = jobs.drop_duplicates(
            subset=["job_id"]
        )
    else:
        jobs = jobs.drop_duplicates()

    # Ensure required columns exist
    required_columns = [
        "title",
        "company_name",
        "location",
        "experience",
        "tags_and_skills",
        "job_description"
    ]

    for column in required_columns:
        if column not in jobs.columns:
            jobs[column] = ""

    # Replace missing values
    jobs["title"] = jobs["title"].fillna("")
    jobs["company_name"] = jobs["company_name"].fillna("")
    jobs["location"] = jobs["location"].fillna("")
    jobs["experience"] = jobs["experience"].fillna("")
    jobs["tags_and_skills"] = jobs["tags_and_skills"].fillna("")
    jobs["job_description"] = jobs["job_description"].fillna("")

    # Create combined text for matching
    jobs["job_text"] = (
        jobs["title"].astype(str) + " " +
        jobs["tags_and_skills"].astype(str) + " " +
        jobs["job_description"].astype(str)
    )

    jobs["job_text"] = jobs["job_text"].apply(clean_text)

    # Remove jobs with empty text
    jobs = jobs[
        jobs["job_text"].str.strip() != ""
    ].copy()

    jobs.reset_index(drop=True, inplace=True)

    print(f"Usable jobs: {len(jobs)}")

    return jobs


# ============================================================
# JOB RECOMMENDATION ENGINE
# ============================================================

def recommend_jobs(user_skills, preferred_role, jobs):
    """Recommend jobs using skill overlap, TF-IDF and role relevance."""

    if not user_skills or not any(str(skill).strip() for skill in user_skills):
        raise ValueError("Please enter at least one skill.")

    if clean_text(preferred_role) not in ROLE_TITLE_PATTERNS:
        raise ValueError("Please select a valid preferred job role.")

    print("\nPreparing TF-IDF model...")

    user_profile = " ".join(user_skills) + " " + preferred_role

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=50000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95
    )

    job_vectors = vectorizer.fit_transform(jobs["job_text"])
    user_vector = vectorizer.transform([user_profile])

    cosine_scores = (
        cosine_similarity(user_vector, job_vectors).flatten() * 100
    )

    user_skill_set = {
        normalize_skill(skill) for skill in user_skills
    }

    skill_scores = []

    for job_skills in jobs["tags_and_skills"]:
        if pd.isna(job_skills):
            required_skills = set()
        else:
            required_skills = {
                normalize_skill(skill)
                for skill in str(job_skills).split(",")
                if skill.strip()
            }

        if required_skills:
            matched_skills = user_skill_set.intersection(required_skills)
            score = len(matched_skills) / len(required_skills) * 100
        else:
            score = 0

        skill_scores.append(score)

    skill_scores = np.array(skill_scores, dtype=float)

    role_scores = jobs["title"].apply(
        lambda title: calculate_role_relevance(title, preferred_role)
    ).to_numpy(dtype=float)

    if np.any(role_scores > 0):
        matching_mask = role_scores > 0
        print(
            f"Exact role matches found: {matching_mask.sum()}"
        )

        jobs = jobs.loc[matching_mask].copy()
        skill_scores = skill_scores[matching_mask]
        cosine_scores = cosine_scores[matching_mask]
        role_scores = role_scores[matching_mask]

        final_scores = (
            0.50 * skill_scores +
            0.20 * cosine_scores +
            0.30 * role_scores
        )
    else:
        print(
            f"No relevant jobs found for {preferred_role}. "
            "Returning empty recommendations."
        )
        return pd.DataFrame(
            columns=list(jobs.columns) + [
                "Skill_Match_Score",
                "Text_Similarity_Score",
                "Role_Relevance_Score",
                "Match_Score"
            ]
        )

    jobs["Skill_Match_Score"] = np.round(skill_scores, 2)
    jobs["Text_Similarity_Score"] = np.round(cosine_scores, 2)
    jobs["Role_Relevance_Score"] = np.round(role_scores, 2)
    jobs["Match_Score"] = np.round(final_scores, 2)

    jobs = jobs.sort_values(
        by="Match_Score",
        ascending=False
    )

    return jobs
