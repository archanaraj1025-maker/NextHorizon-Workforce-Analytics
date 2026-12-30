# NextHorizon Workforce Analytics

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![Power BI](https://img.shields.io/badge/Power%20BI-Analytics-F2C811?logo=powerbi)
![AWS](https://img.shields.io/badge/AWS-Cloud-232F3E?logo=amazonaws)
![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)

### AI-Powered Job Recommendation & Career Guidance

An end-to-end workforce analytics and career intelligence platform that combines live job-market data, machine learning-based job recommendations, skill-gap analysis, personalized career roadmaps, and engineering student guidance.

**Explore live opportunities, understand your skill gaps, and plan your career with data-driven insights.**

<p align="center">

  **[Live Dashboard](https://nexthorizon-workforce-analytics-hkc5uasuf9kaqnxshwfnhi.streamlit.app/)**
  |
  **[FastAPI Backend](https://nexthorizon-workforce-api.onrender.com/)**
  |
  **[Swagger API Docs](https://nexthorizon-workforce-api.onrender.com/docs)**

</p>

---

## Project Overview

NextHorizon Workforce Analytics is a career intelligence platform designed to connect job-market insights with personalized career development.

It processes historical and live job postings to identify hiring trends, demanded skills, job roles, salary insights, and employment opportunities.

The platform combines data engineering, cloud storage, machine learning, REST APIs, and interactive dashboards to provide practical career guidance.

## Key Features

### 1. Live Job Market

- Fetch current job listings using the Adzuna API.
- Search jobs by keyword and location.
- Explore live job opportunities.
- View job information and search results.

### 2. Live AI Job Recommendations

- Generate recommendations from live Adzuna job listings.
- Generate recommendations using the latest jobs available through AWS S3.
- Match candidate skills with job requirements.
- Identify missing and relevant skills.
- Generate personalized career roadmaps.

### 3. AI Workforce Assistant

Integrated FastAPI-powered assistant that supports:

- Job-market questions and analytics.
- In-demand skills and job-role insights.
- Location and salary-related queries.
- Engineering student career guidance.
- Branch-specific learning roadmaps.
- Project suggestions and career preparation milestones.

Student guidance supports engineering branches including ECE, CSE/IT, Electrical, Mechanical, Civil, and AI/Data Science.

### 4. Candidate Profile

- Enter technical skills.
- Select a preferred job role.
- Generate personalized job recommendations.
- Analyze skill gaps.
- Explore a career development roadmap.
- Filter recommendations by company, location, and experience.

### 5. Skill Gap Analysis

- Compare existing skills with job requirements.
- Identify missing skills.
- Highlight relevant skills for a target role.
- Generate a structured skill-gap report.

### 6. Career Roadmap

- Identify priority skills.
- Organize learning recommendations.
- Generate structured career-development steps.
- Support technical preparation and project planning.

### 7. Power BI Dashboard

The Power BI report contains 11 pages:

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

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, TF-IDF, Cosine Similarity |
| Big Data | PySpark |
| Database & Querying | SQL, Amazon Athena |
| Cloud Storage | AWS S3 |
| Workflow Automation | Apache Airflow |
| Backend API | FastAPI |
| API Server | Uvicorn |
| Frontend Dashboard | Streamlit |
| Data Visualization | Plotly, Power BI |
| Live Job Data | Adzuna API |
| Version Control | Git, GitHub |
| Deployment | Streamlit Community Cloud, Render |

---

## System Architecture

```mermaid
flowchart TD
    A[Historical Job Dataset] --> B[Data Cleaning and Validation]
    B --> C[Python and Pandas Processing]
    C --> D[PySpark Processing]
    D --> E[Processed CSV and Parquet]
    E --> F[AWS S3 Storage]
    F --> G[Amazon Athena]
    G --> H[Job Market Analytics]

    I[Adzuna Live Job API] --> J[Live Job Processing]
    J --> K[Live Job Recommendations]

    L[Apache Airflow] --> C
    L --> F

    H --> M[Machine Learning and Career Intelligence]
    K --> M

    M --> N[Job Recommendations]
    M --> O[Skill Gap Analysis]
    M --> P[Career Roadmaps]

    Q[FastAPI Backend] --> R[AI Workforce Assistant]
    M --> Q

    N --> S[Streamlit Dashboard]
    O --> S
    P --> S
    R --> S

    H --> T[Power BI Dashboard]
```

---

## AI and Recommendation Methodology

The platform combines data processing and machine-learning techniques to generate career insights.

### Job Recommendation

- Skill-based matching.
- Preferred-role relevance.
- TF-IDF text representation.
- Cosine similarity for textual matching.
- Ranked job recommendations.

### Skill Gap Analysis

- Extract relevant job skills.
- Compare candidate skills with job requirements.
- Identify missing skills.
- Generate a structured skill-gap report.

### Career Roadmap

- Prioritize relevant missing skills.
- Generate learning recommendations.
- Organize career-development milestones.

### AI Workforce Assistant

The current assistant uses deterministic, rule-based question routing and structured student-guidance logic through FastAPI. Candidate matching uses the existing machine-learning and text-similarity workflow.

**Implementation note:** The assistant is not currently an LLM-based generative chatbot.

---

## FastAPI Backend

The FastAPI backend exposes workforce analytics and career guidance functionality through REST endpoints.

**Live API:**
https://nexthorizon-workforce-api.onrender.com/

**Interactive API Documentation:**
https://nexthorizon-workforce-api.onrender.com/docs

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome information |
| GET | `/health` | API and dataset health |
| POST | `/api/ask` | Workforce and student-guidance queries |
| GET | `/api/skills` | In-demand skills |
| GET | `/api/locations` | Job locations |
| GET | `/api/roles` | Job roles |
| GET | `/api/salary` | Salary insights |
| GET | `/api/recommendations` | Default-profile recommendations |
| GET | `/api/skill-gap` | Default-profile skill gaps |
| GET | `/api/career-roadmap` | Default-profile roadmap |
| POST | `/api/candidate-analysis` | Personalized candidate analysis |
| GET | `/api/cache-info` | Cache information |

### Example API Request

```json
{
  "question": "Create a learning roadmap for an ECE second-year student."
}
```

### Example Health Check

```json
{
  "status": "healthy",
  "dataset_loaded": true,
  "total_jobs": 97682
}
```

The health response reflects the deployed API verification at the time of documentation and may change with future dataset updates.

---

## AWS and Apache Airflow

The project includes a data pipeline that integrates:

- Python-based data preparation.
- PySpark processing.
- AWS S3 storage.
- Apache Airflow workflow orchestration.
- Amazon Athena SQL querying.

Processed datasets and generated outputs are organized for analytics and recommendation workflows.

**Athena database:** `careerpulse_db`

---

## Power BI Dashboard

The project includes an interactive Power BI report with 11 dashboard pages.

### Download Dashboard

[Download NextHorizon Workforce Analytics PBIX](powerbi/NextHorizon_Workforce_Analytics.pbix)

### Dashboard Screenshots

| Dashboard | Preview |
|---|---|
| Page 01 | ![Dashboard 01](screenshots/dashboard-01.jpeg) |
| Page 02 | ![Dashboard 02](screenshots/dashboard-02.jpeg) |
| Page 03 | ![Dashboard 03](screenshots/dashboard-03.jpeg) |
| Page 04 | ![Dashboard 04](screenshots/dashboard-04.jpeg) |
| Page 05 | ![Dashboard 05](screenshots/dashboard-05.jpeg) |
| Page 06 | ![Dashboard 06](screenshots/dashboard-06.jpeg) |
| Page 07 | ![Dashboard 07](screenshots/dashboard-07.jpeg) |
| Page 08 | ![Dashboard 08](screenshots/dashboard-08.jpeg) |
| Page 09 | ![Dashboard 09](screenshots/dashboard-09.jpeg) |
| Page 10 | ![Dashboard 10](screenshots/dashboard-10.jpeg) |
| Page 11 | ![Dashboard 11](screenshots/dashboard-11.jpeg) |

---

## Project Structure

```text
NextHorizon_Workforce_Analytics/
â”‚
â”œâ”€â”€ agent/
â”‚   â””â”€â”€ workforce_agent.py
â”‚
â”œâ”€â”€ airflow/
â”‚   â””â”€â”€ Airflow DAGs
â”‚
â”œâ”€â”€ api/
â”‚   â””â”€â”€ main.py
â”‚
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ app.py
â”‚   â”œâ”€â”€ requirements.txt
â”‚   â”œâ”€â”€ components/
â”‚   â””â”€â”€ utils/
â”‚
â”œâ”€â”€ config/
â”‚   â””â”€â”€ user_profile.json
â”‚
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/
â”‚   â”œâ”€â”€ processed/
â”‚   â”œâ”€â”€ live/
â”‚   â”œâ”€â”€ output/
â”‚   â””â”€â”€ powerbi/
â”‚
â”œâ”€â”€ outputs/
â”‚   â”œâ”€â”€ job_recommendations.csv
â”‚   â”œâ”€â”€ skill_gap.csv
â”‚   â””â”€â”€ career_roadmap.csv
â”‚
â”œâ”€â”€ powerbi/
â”‚   â””â”€â”€ NextHorizon_Workforce_Analytics.pbix
â”‚
â”œâ”€â”€ screenshots/
â”‚   â””â”€â”€ dashboard screenshots
â”‚
â”œâ”€â”€ spark/
â”œâ”€â”€ sql/
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ adzuna_api.py
â”‚   â”œâ”€â”€ career_roadmap.py
â”‚   â”œâ”€â”€ clean_live_jobs.py
â”‚   â”œâ”€â”€ fetch_live_jobs.py
â”‚   â”œâ”€â”€ job_market_analysis.py
â”‚   â”œâ”€â”€ job_matching.py
â”‚   â”œâ”€â”€ live_job_matching.py
â”‚   â”œâ”€â”€ live_pyspark_processing.py
â”‚   â”œâ”€â”€ run_ai_pipeline.py
â”‚   â”œâ”€â”€ s3_live_jobs.py
â”‚   â””â”€â”€ skill_gap_analysis.py
â”‚
â”œâ”€â”€ tests/
â”‚
â”œâ”€â”€ render.yaml
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ requirements-agent.txt
â”œâ”€â”€ requirements-cloud.txt
â”œâ”€â”€ README.md
â””â”€â”€ .gitignore
```

---

## Installation and Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/archanaraj1025-maker/NextHorizon-Workforce-Analytics.git

cd NextHorizon_Workforce_Analytics
```

### 2. Create Virtual Environment

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

For the main analytics project:

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

For the FastAPI backend:

```bash
pip install -r requirements-agent.txt
```

### 4. Configure Environment Variables

Create a local `.env` file or configure the required environment variables for your services.

Never commit API keys, AWS credentials, or other secrets to GitHub.

### 5. Run Streamlit Dashboard

```bash
python -m streamlit run app/app.py
```

Open:

`http://localhost:8501`

### 6. Run FastAPI Backend

Open another terminal from the project root:

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

Open:

- API: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- Swagger: http://127.0.0.1:8000/docs

### 7. Connect Streamlit to Local API

In the same PowerShell session where Streamlit is started:

```powershell
$env:NEXTHORIZON_API_URL = "http://127.0.0.1:8000"

python -m streamlit run app/app.py
```

Without this variable, the application uses its configured default API URL.

### 8. Run the Data Pipeline

```bash
python src/run_ai_pipeline.py
```

Generated reports are saved in the `outputs/` directory.

---

## Deployment

### Streamlit Community Cloud

The Streamlit dashboard is deployed using the GitHub repository.

**Live Application:**

https://nexthorizon-workforce-analytics-hkc5uasuf9kaqnxshwfnhi.streamlit.app/

### Render

The FastAPI backend is deployed on Render.

**Live API:**

https://nexthorizon-workforce-api.onrender.com/

**Swagger Documentation:**

https://nexthorizon-workforce-api.onrender.com/docs

**Health Check:**

https://nexthorizon-workforce-api.onrender.com/health

The API deployment has been externally tested, including its health endpoint and engineering student-guidance response.

---

## Future Enhancements

- Expand live job sources and market coverage.
- Improve recommendation ranking and explainability.
- Add more engineering career pathways.
- Enhance salary prediction and market forecasting.
- Introduce additional interactive analytics.
- Explore LLM-based conversational career assistance.

---

## Author

**Archana Raj**

- GitHub: [archanaraj1025-maker](https://github.com/archanaraj1025-maker)
- Project Repository: [NextHorizon Workforce Analytics](https://github.com/archanaraj1025-maker/NextHorizon-Workforce-Analytics)
- Live Dashboard: [Open Application](https://nexthorizon-workforce-analytics-hkc5uasuf9kaqnxshwfnhi.streamlit.app/)

---

*NextHorizon Workforce Analytics â€” Turning Job Market Data into Career Intelligence.*
