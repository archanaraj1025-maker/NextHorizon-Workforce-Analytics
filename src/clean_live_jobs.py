from pathlib import Path

import pandas as pd

INPUT_FILE = Path("data/live/adzuna_live_jobs.csv")
OUTPUT_FILE = Path("data/live/adzuna_cleaned_jobs_latest.csv")

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE)

print("\n========== LIVE JOB CLEANING ==========")
print("Original rows:", len(df))

# 1. Remove records without job titles
df["title"] = df["title"].fillna("").astype(str).str.strip()
df = df[df["title"] != ""].copy()

# 2. Remove duplicate job records
if "job_id" in df.columns:
    df = df.drop_duplicates(subset=["job_id"], keep="first")
else:
    df = df.drop_duplicates(
        subset=["title", "company_name", "location"],
        keep="first"
    )

# 3. Fill missing text fields
text_columns = [
    "company_name",
    "location",
    "job_description",
    "currency",
    "source"
]

for col in text_columns:
    if col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()

if "company_name" in df.columns:
    df["company_name"] = df["company_name"].replace("", "Unknown")

if "location" in df.columns:
    df["location"] = df["location"].replace("", "Unknown")

# 4. Convert salary columns to numeric
for col in ["minimum_salary", "maximum_salary"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# 5. Standardize job posting dates
if "job_uploaded" in df.columns:
    df["job_uploaded"] = pd.to_datetime(
        df["job_uploaded"],
        errors="coerce",
        utc=True
    )

# 6. Validate job URLs without deleting records
if "job_url" in df.columns:
    df["job_url"] = df["job_url"].fillna("").astype(str).str.strip()
    df["job_url_valid"] = df["job_url"].str.startswith(
        ("https://", "http://")
    )
else:
    df["job_url"] = ""
    df["job_url_valid"] = False

# 7. Save cleaned data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

# 8. Final report
print("\n========== CLEANING REPORT ==========")
print("Final rows:", len(df))
print("Removed rows:", "Original rows - Final rows =", "see counts above")
print("Duplicate job IDs:", df["job_id"].duplicated().sum()
      if "job_id" in df.columns else "Not available")
print("Missing titles:", (df["title"] == "").sum())
print("Missing company names:",
      (df["company_name"] == "Unknown").sum()
      if "company_name" in df.columns else "Not available")
print("Missing salary records:",
      df["minimum_salary"].isna().sum()
      if "minimum_salary" in df.columns else "Not available")
print("Valid job URLs:", df["job_url_valid"].sum())
print("Invalid or missing job URLs:", (~df["job_url_valid"]).sum())

print("\nOutput saved:", OUTPUT_FILE)
print("\nSample cleaned jobs:")
print(df[["title", "company_name", "location", "job_url"]].head(5).to_string(index=False))

print("\nLive job cleaning completed!")
