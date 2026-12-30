
from pathlib import Path
import re
from functools import lru_cache

import pandas as pd


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "jobs_cleaned.csv"
)


# ==========================================
# LOAD DATASET WITH CACHE
# ==========================================

@lru_cache(maxsize=1)
def load_jobs():
    """Load the actual cleaned job dataset."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(
        DATA_PATH,
        low_memory=False
    )

    required = [
        "title",
        "company_name",
        "location",
        "tags_and_skills"
    ]

    for col in required:
        if col not in df.columns:
            raise ValueError(
                f"Required column missing: {col}"
            )

    return df


# ==========================================
# SKILL EXTRACTION
# ==========================================

def split_skills(value):
    """Extract skills from job skill tags."""

    if pd.isna(value):
        return []

    skills = re.split(
        r"[,;|]",
        str(value)
    )

    return [
        skill.strip().lower()
        for skill in skills
        if skill.strip()
    ]


# ==========================================
# TOP SKILLS
# ==========================================

def top_skills(limit=10):

    df = load_jobs()

    counts = {}

    for value in df["tags_and_skills"].dropna():

        for skill in set(split_skills(value)):

            counts[skill] = (
                counts.get(skill, 0) + 1
            )

    result = sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True
    )[:limit]

    return [
        {
            "skill": skill,
            "job_count": int(count)
        }
        for skill, count in result
    ]


# ==========================================
# TOP LOCATIONS
# ==========================================

def top_locations(limit=10):

    df = load_jobs()

    values = (
        df["location"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]

    counts = values.value_counts().head(limit)

    return [
        {
            "location": str(name),
            "job_count": int(count)
        }
        for name, count in counts.items()
    ]


# ==========================================
# TOP JOB ROLES
# ==========================================

def top_roles(limit=10):

    df = load_jobs()

    values = (
        df["title"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]

    counts = values.value_counts().head(limit)

    return [
        {
            "job_title": str(name),
            "job_count": int(count)
        }
        for name, count in counts.items()
    ]


# ==========================================
# SALARY ANALYSIS
# ==========================================

def salary_insights(limit=10):

    df = load_jobs().copy()

    required_salary_columns = [
        "minimum_salary",
        "maximum_salary",
        "currency",
        "title"
    ]

    missing_columns = [
        col
        for col in required_salary_columns
        if col not in df.columns
    ]

    if missing_columns:
        return {
            "message": "Salary columns unavailable.",
            "missing_columns": missing_columns
        }

    df["minimum_salary"] = pd.to_numeric(
        df["minimum_salary"],
        errors="coerce"
    )

    df["maximum_salary"] = pd.to_numeric(
        df["maximum_salary"],
        errors="coerce"
    )

    salary_data = df.dropna(
        subset=[
            "minimum_salary",
            "maximum_salary"
        ]
    ).copy()

    salary_data = salary_data[
        (salary_data["minimum_salary"] >= 0)
        &
        (
            salary_data["maximum_salary"]
            >= salary_data["minimum_salary"]
        )
    ]

    if salary_data.empty:

        return {
            "salary_records": 0,
            "currency_summary": [],
            "message": "No valid salary records found."
        }

    salary_data["currency"] = (
        salary_data["currency"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    salary_data.loc[
        salary_data["currency"] == "",
        "currency"
    ] = "Unknown"

    summary = (
        salary_data
        .groupby("currency")
        .agg(
            jobs=("title", "count"),
            average_minimum=("minimum_salary", "mean"),
            average_maximum=("maximum_salary", "mean"),
            median_minimum=("minimum_salary", "median"),
            median_maximum=("maximum_salary", "median")
        )
        .reset_index()
        .sort_values(
            "jobs",
            ascending=False
        )
        .head(limit)
    )

    summary = summary.round(2)

    return {
        "salary_records": int(len(salary_data)),
        "currency_summary": summary.to_dict(
            orient="records"
        )
    }


# ==========================================
# QUESTION LIMIT EXTRACTION
# ==========================================

def extract_limit(question, default=10):

    match = re.search(
        r"\b(?:top|first|show)\s+(\d+)\b",
        question
    )

    if match:

        return max(
            1,
            min(int(match.group(1)), 50)
        )

    return default


# ==========================================
# AI WORKFORCE QUESTION ANSWERING
# ==========================================

def answer_query(question):
    """
    Answer supported workforce analytics questions.

    This is a rule-based analytics agent,
    not an external LLM.
    """

    question = str(question).lower().strip()

    if not question:

        return {
            "answer": "Please enter a question."
        }

    limit = extract_limit(question)

    # SKILLS

    if any(
        word in question
        for word in [
            "skill",
            "technology",
            "technologies"
        ]
    ):

        return {
            "question": question,
            "type": "top_skills",
            "data": top_skills(limit)
        }

    # LOCATIONS

    if any(
        word in question
        for word in [
            "location",
            "city",
            "place"
        ]
    ):

        return {
            "question": question,
            "type": "top_locations",
            "data": top_locations(limit)
        }

    # SALARY

    if any(
        word in question
        for word in [
            "salary",
            "pay",
            "package",
            "compensation"
        ]
    ):

        return {
            "question": question,
            "type": "salary_insights",
            "data": salary_insights(limit)
        }

    # JOB ROLES

    if any(
        word in question
        for word in [
            "job",
            "role",
            "position",
            "title"
        ]
    ):

        return {
            "question": question,
            "type": "top_roles",
            "data": top_roles(limit)
        }

    return {
        "question": question,
        "answer": (
            "I can currently answer questions about "
            "top skills, job roles, locations "
            "and salary insights."
        )
    }


# ==========================================
# MAIN TEST
# ==========================================

if __name__ == "__main__":

    print("\nNextHorizon Workforce Agent")

    print("\nDataset:", DATA_PATH)

    print(
        "\nTotal jobs:",
        len(load_jobs())
    )

    print("\nTop 5 Skills:")

    print(top_skills(5))

    print("\nTop 5 Locations:")

    print(top_locations(5))

    print("\nTop 5 Job Roles:")

    print(top_roles(5))

    print("\nSalary Insights:")

    print(salary_insights(5))

    print("\nAgent Question Test:")

    print(
        answer_query(
            "What are the top 5 skills?"
        )
    )

