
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
    """Recommend jobs using skill overlap and TF-IDF."""

    print("\nPreparing TF-IDF model...")

    # Create user profile text
    user_profile = (
        " ".join(user_skills) + " " +
        preferred_role
    )

    # TF-IDF vectorization
    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=50000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95
    )

    job_vectors = vectorizer.fit_transform(
        jobs["job_text"]
    )

    user_vector = vectorizer.transform(
        [user_profile]
    )

    # Text similarity score
    similarity_scores = cosine_similarity(
        user_vector,
        job_vectors
    ).flatten()

    # Convert similarity to percentage
    cosine_scores = similarity_scores * 100

    # Skill matching
    user_skill_set = set(user_skills)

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
            matched_skills = (
                user_skill_set.intersection(
                    required_skills
                )
            )

            score = (
                len(matched_skills) /
                len(required_skills)
            ) * 100
        else:
            score = 0

        skill_scores.append(score)

    # Convert Python list to NumPy array
    skill_scores = np.array(
        skill_scores,
        dtype=float
    )

    # Final combined score
    final_scores = (
        0.65 * skill_scores +
        0.35 * cosine_scores
    )

    # Add scores to job dataset
    jobs = jobs.copy()

    jobs["Skill_Match_Score"] = np.round(
        skill_scores, 2
    )

    jobs["Text_Similarity_Score"] = np.round(
        cosine_scores, 2
    )

    jobs["Match_Score"] = np.round(
        final_scores, 2
    )

    # Sort by final score
    jobs = jobs.sort_values(
        by="Match_Score",
        ascending=False
    )

    return jobs


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    print("=" * 60)
    print("AI JOB MARKET INTELLIGENCE")
    print("JOB RECOMMENDATION ENGINE")
    print("=" * 60)

    # Load user profile
    user_skills, preferred_role = load_user_profile()

    # Load jobs
    jobs = load_job_data()

    # Generate recommendations
    recommendations = recommend_jobs(
        user_skills,
        preferred_role,
        jobs
    )

    # Select top recommendations
    top_jobs = recommendations.head(TOP_N)

    # Create output folder
    os.makedirs("outputs", exist_ok=True)

    # Save recommendations
    top_jobs.to_csv(
        OUTPUT_PATH,
        index=False
    )

    # Display results
    display_columns = [
        "title",
        "company_name",
        "location",
        "experience",
        "Skill_Match_Score",
        "Text_Similarity_Score",
        "Match_Score"
    ]

    print("\n" + "=" * 60)
    print("TOP JOB RECOMMENDATIONS")
    print("=" * 60)

    print(
        top_jobs[display_columns].to_string(
            index=False
        )
    )

    print("\n" + "=" * 60)
    print("Recommendations saved successfully!")
    print(f"Output: {OUTPUT_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    main()
