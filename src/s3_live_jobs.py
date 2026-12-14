from io import BytesIO

import boto3
import pandas as pd


BUCKET_NAME = "ai-job-market-intelligence-archana"
AWS_REGION = "ap-southeast-2"

LIVE_JOBS_KEY = "processed-live-jobs/adzuna_cleaned_jobs.csv"


def load_live_jobs_from_s3():
    """
    Load the latest cleaned live jobs uploaded by Airflow to S3.
    Returns a pandas DataFrame.
    """

    s3 = boto3.client(
        "s3",
        region_name=AWS_REGION
    )

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=LIVE_JOBS_KEY
    )

    jobs = pd.read_csv(
        BytesIO(response["Body"].read())
    )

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

    missing_columns = [
        column for column in required_columns
        if column not in jobs.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    jobs = jobs.dropna(subset=["title"]).copy()
    jobs["title"] = jobs["title"].astype(str).str.strip()
    jobs = jobs[jobs["title"] != ""]

    jobs = jobs.drop_duplicates(
        subset=["job_id"],
        keep="first"
    )

    return jobs.reset_index(drop=True)
