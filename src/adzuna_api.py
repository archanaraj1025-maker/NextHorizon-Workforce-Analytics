import os
import requests
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

def fetch_live_jobs(query="Python", location="India", results_per_page=10):
    if not APP_ID or not APP_KEY:
        raise ValueError("Adzuna credentials missing. Check your .env file.")

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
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

        print(f"Connection successful!")
        print(f"Live jobs received: {len(jobs)}")

        for index, job in enumerate(jobs[:5], start=1):
            company = job.get("company", {}).get("display_name", "Not available")
            location = job.get("location", {}).get("display_name", "Not available")

            print(f"\n{index}. {job.get('title', 'Untitled')}")
            print(f"   Company: {company}")
            print(f"   Location: {location}")

    except Exception as error:
        print(f"API test failed: {error}")
