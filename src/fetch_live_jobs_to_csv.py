
import sys
from pathlib import Path

import pandas as pd
import requests

from src.adzuna_api import fetch_live_jobs

OUTPUT_FILE = Path("data/live/adzuna_live_jobs.csv")

JOB_ROLES = [
    "Python Developer",
    "Data Analyst",
    "Data Engineer",
    "Java Developer",
    "Software Developer",
    "Web Developer",
    "Frontend Developer",
    "Backend Developer",
    "Machine Learning Engineer",
    "AI Engineer",
    "SQL Developer",
    "Cloud Engineer",
    "DevOps Engineer",
    "Business Analyst",
    "Full Stack Developer",
]

JOBS_PER_ROLE = 10


def main():
    print("\n========== ADZUNA MULTI-ROLE JOB FETCH ==========")

    all_jobs = []

    for role in JOB_ROLES:
        print(f"\nFetching: {role}")

        try:
            jobs = fetch_live_jobs(
                query=role,
                location="India",
                results_per_page=JOBS_PER_ROLE,
            )

            print(f"Jobs received: {len(jobs)}")

            for job in jobs:
                company = job.get("company") or {}
                location = job.get("location") or {}

                all_jobs.append({
                    "job_id": job.get("id"),
                    "title": job.get("title"),
                    "company_name": company.get("display_name"),
                    "location": location.get("display_name"),
                    "job_description": job.get("description"),
                    "job_uploaded": job.get("created"),
                    "minimum_salary": job.get("salary_min"),
                    "maximum_salary": job.get("salary_max"),
                    "currency": "INR",
                    "job_url": job.get("redirect_url"),
                    "source": "Adzuna",
                })

        except (
            requests.RequestException,
            RuntimeError,
            ValueError,
            TypeError,
            KeyError,
        ) as error:
            print(f"Failed for {role}: {error}")

    if not all_jobs:
        raise RuntimeError("No live jobs received from Adzuna API.")

    df = pd.DataFrame(all_jobs)

    # Remove duplicate jobs using job_id
    df = df.drop_duplicates(subset=["job_id"], keep="first")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print("\n========== FINAL FETCH REPORT ==========")
    print("Total unique jobs:", len(df))
    print("Unique job titles:", df["title"].nunique())
    print("\nJobs by title:")
    print(df["title"].value_counts().to_string())

    print("\nOutput file:", OUTPUT_FILE)
    print("\nLive multi-role job CSV created successfully!")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError, TypeError) as error:
        print("Live job fetch failed:", error)
        sys.exit(1)
