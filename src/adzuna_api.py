import os
import requests
from dotenv import load_dotenv

load_dotenv()


def get_config_value(key):
    # First check local .env or environment variables
    value = os.getenv(key)

    if value:
        return value

    # If running on Streamlit Cloud, check Streamlit Secrets
    try:
        import streamlit as st
        return st.secrets.get(key)
    except Exception:
        return None


def fetch_live_jobs(query="Python", location="India", results_per_page=10):
    app_id = get_config_value("ADZUNA_APP_ID")
    app_key = get_config_value("ADZUNA_APP_KEY")

    if not app_id or not app_key:
        raise ValueError(
            "Adzuna credentials missing. Configure ADZUNA_APP_ID "
            "and ADZUNA_APP_KEY in .env or Streamlit Cloud Secrets."
        )

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    params = {
        "app_id": app_id,
        "app_key": app_key,
        "results_per_page": results_per_page,
        "what": query,
        "where": location,
        "content-type": "application/json"
    }

    response = requests.get(url, params=params, timeout=30)

    if response.status_code != 200:
        raise RuntimeError(
            f"Adzuna API request failed. HTTP status: {response.status_code}"
        )

    data = response.json()
    return data.get("results", [])


if __name__ == "__main__":
    print("Connecting to Adzuna API...")

    try:
        jobs = fetch_live_jobs()

        print("Connection successful!")
        print(f"Live jobs received: {len(jobs)}")

        for index, job in enumerate(jobs[:5], start=1):
            company = job.get("company", {}).get("display_name", "Not available")
            location = job.get("location", {}).get("display_name", "Not available")

            print(f"\n{index}. {job.get('title', 'Untitled')}")
            print(f"   Company: {company}")
            print(f"   Location: {location}")

    except Exception as error:
        print(f"API test failed: {error}")
