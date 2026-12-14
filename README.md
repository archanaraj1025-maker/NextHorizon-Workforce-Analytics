# NextHorizon Workforce Analytics

An end-to-end job market analytics and AI-powered career intelligence project built using Python, SQL, PySpark, AWS, Apache Airflow, Amazon Athena, and Power BI.

## Project Overview

NextHorizon Workforce Analytics analyzes job market data to identify hiring trends, in-demand skills, salary patterns, and career opportunities. It also provides job recommendations, skill gap analysis, and a structured learning roadmap.

The project uses a dataset containing approximately 50,000 job records.

## Project Objectives

- Analyze job market trends and hiring patterns.
- Identify the most demanded skills and technologies.
- Explore salary and experience distributions.
- Generate job recommendations based on user skills.
- Identify missing skills for a preferred career role.
- Create a prioritized career learning roadmap.
- Automate AI/ML pipeline execution and AWS S3 uploads.
- Visualize insights through an interactive Power BI dashboard.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, TF-IDF, Cosine Similarity |
| Big Data Processing | PySpark |
| Cloud Storage | AWS S3 |
| Workflow Automation | Apache Airflow |
| Query Engine | Amazon Athena |
| Database Querying | SQL |
| Visualization | Power BI |
| Version Control | Git, GitHub |

## Project Architecture

1. **Data Source:** Job market dataset containing approximately 50,000 records.
2. **Data Cleaning and Validation:** Python and Pandas for data preparation and validation.
3. **Data Processing:** PySpark for distributed data processing and Parquet generation.
4. **Cloud Storage:** AWS S3 for storing datasets and generated outputs.
5. **Workflow Automation:** Apache Airflow orchestrates the AI/ML pipeline and S3 uploads.
6. **AI/ML Intelligence:** Job matching, skill gap analysis, and career roadmap generation.
7. **Data Querying:** Amazon Athena queries structured data stored in S3.
8. **Visualization:** Power BI dashboard presents market and career insights.

## AI/ML Features

### 1. AI-Based Job Recommendation

- Uses user skills and preferred job role.
- Calculates skill matching scores.
- Uses TF-IDF and text similarity for job-description matching.
- Generates ranked job recommendations.

Output: `outputs/job_recommendations.csv`

### 2. Skill Gap Analysis

- Compares user skills with job market requirements.
- Identifies missing or in-demand skills.
- Produces a skill gap report.

Output: `outputs/skill_gap.csv`

### 3. Career Roadmap

- Selects relevant missing skills.
- Assigns learning priorities.
- Provides suggested learning duration and topics.

Output: `outputs/career_roadmap.csv`

The roadmap currently uses a predefined learning map for Data Analyst roles.

## Apache Airflow Automation

The Airflow DAG is named `ai_job_market_intelligence`.

It contains two tasks:

1. `run_ai_pipeline` – executes the three AI/ML modules.
2. `upload_outputs_to_s3` – uploads the generated CSV files to AWS S3.

The workflow is manually triggered using `schedule=None`.

## AWS and Amazon Athena

AWS S3 stores processed data and AI/ML outputs.

Amazon Athena is used to query job market analytics and AI/ML output tables.

Athena database: `careerpulse_db`

Tables include:
- demanded_skills
- experience_distribution
- salary_by_role
- top_companies
- top_job_titles
- top_locations
- job_recommendations
- skill_gap
- career_roadmap

## Power BI Dashboard

The interactive dashboard contains 11 pages:

1. Home / Landing Page
2. Market Overview
3. Skills & Technology Analysis
4. Salary & Compensation
5. Experience & Seniority
6. Company & Employer Analysis
7. Location & Geographic Analysis
8. AI Job Recommendation
9. Skill Gap
10. Career Roadmap
11. Live Analytics

### Download Power BI Dashboard

[Download NextHorizon Workforce Analytics PBIX](powerbi/NextHorizon_Workforce_Analytics.pbix)

## Dashboard Screenshots

The following images showcase all 11 pages of the interactive Power BI dashboard.

### Dashboard Page 01

![Dashboard Page 01](screenshots/dashboard-01.jpeg)

### Dashboard Page 02

![Dashboard Page 02](screenshots/dashboard-02.jpeg)

### Dashboard Page 03

![Dashboard Page 03](screenshots/dashboard-03.jpeg)

### Dashboard Page 04

![Dashboard Page 04](screenshots/dashboard-04.jpeg)

### Dashboard Page 05

![Dashboard Page 05](screenshots/dashboard-05.jpeg)

### Dashboard Page 06

![Dashboard Page 06](screenshots/dashboard-06.jpeg)

### Dashboard Page 07

![Dashboard Page 07](screenshots/dashboard-07.jpeg)

### Dashboard Page 08

![Dashboard Page 08](screenshots/dashboard-08.jpeg)

### Dashboard Page 09

![Dashboard Page 09](screenshots/dashboard-09.jpeg)

### Dashboard Page 10

![Dashboard Page 10](screenshots/dashboard-10.jpeg)

### Dashboard Page 11

![Dashboard Page 11](screenshots/dashboard-11.jpeg)

## Project Structure

```text
NextHorizon_Workforce_Analytics/
│
├── airflow/                  # Airflow DAGs and workflow automation
├── app/                      # Streamlit web application
├── config/                   # Candidate profile configuration
├── data/                     # Input and processed datasets
├── outputs/                  # AI/ML generated CSV reports
├── powerbi/                  # Power BI dashboard file
├── screenshots/              # 11 dashboard screenshots
├── spark/                    # Spark processing resources
├── sql/                      # SQL queries
├── src/                      # Core Python source modules
│   ├── adzuna_api.py
│   ├── career_roadmap.py
│   ├── clean_live_jobs.py
│   ├── fetch_live_jobs.py
│   ├── job_market_analysis.py
│   ├── job_matching.py
│   ├── live_job_matching.py
│   ├── live_pyspark_processing.py
│   ├── run_ai_pipeline.py
│   ├── s3_live_jobs.py
│   └── skill_gap_analysis.py
│
├── tests/                    # Project tests
├── analysis.py
├── pyspark_s3.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

Clone the repository using `git clone https://github.com/archanaraj1025-maker/NextHorizon-Workforce-Analytics.git` and open the project folder `NextHorizon_Workforce_Analytics`.

### 2. Create and Activate Virtual Environment

Run `python3 -m venv .venv` and then `source .venv/bin/activate`.

### 3. Install Dependencies

Run `pip install -r requirements.txt`.

## Running the Streamlit Application

Run `streamlit run app/app.py` to start the application.

## Running the AI/ML Pipeline

Run `python src/run_ai_pipeline.py` to execute the AI/ML pipeline. Generated reports are saved in the `outputs/` directory.

## Live Job Analytics

The project integrates live job data using the Adzuna API, including live job matching and recommendations. Configure API credentials in a local `.env` file. Never upload API keys or credentials to GitHub.

## Future Enhancements

- Integrate additional live job data sources.
- Expand job recommendations to more career roles.
- Develop more advanced recommendation models.
- Enhance automated reporting and dashboard integration.

## Author

**Archana**

GitHub: https://github.com/archanaraj1025-maker

---

*This project was developed as a portfolio project to demonstrate data engineering, cloud integration, machine learning, workflow automation, and business intelligence skills.*
