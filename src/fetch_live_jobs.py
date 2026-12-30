from pathlib import Path

import pandas as pd

from adzuna_api import fetch_live_jobs

OUTPUT_DIR = Path("data/live")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Fetching live jobs from Adzuna...")

jobs = fetch_live_jobs(
    query="Python",
    location="India",
    results_per_page=50
)

if not jobs:
    print("No live jobs received.")
else:
    records = []

    for job in jobs:
        records.append({
            "job_id": job.get("id"),
            "title": job.get("title"),
            "company_name": job.get("company", {}).get("display_name"),
            "location": job.get("location", {}).get("display_name"),
            "job_description": job.get("description"),
            "job_uploaded": job.get("created"),
            "minimum_salary": job.get("salary_min"),
            "maximum_salary": job.get("salary_max"),
            "currency": "INR",
            "job_url": job.get("redirect_url"),
            "source": "Adzuna"
        })

    df = pd.DataFrame(records)
    output_file = OUTPUT_DIR / "adzuna_live_jobs.csv"
    df.to_csv(output_file, index=False)

    print(f"\nLive jobs saved: {len(df)}")
    print(f"File: {output_file}")
    print("\nSample jobs:")
    print(df[["title", "company_name", "location"]].head())
