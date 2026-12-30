
import os
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import requests


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==================================================
# 2. FASTAPI CONFIGURATION
# ==================================================

API_BASE_URL = os.getenv(
    "NEXTHORIZON_API_URL",
    "https://nexthorizon-workforce-api.onrender.com"
).rstrip("/")

API_TIMEOUT = 60


# ==================================================
# 3. IMPORT EXISTING ML MODULES
# ==================================================

from src.job_matching import (
    load_job_data,
    recommend_jobs,
    normalize_skill
)

from src.skill_gap_analysis import analyze_skill_gaps

from src.career_roadmap import generate_career_roadmap

from src.adzuna_api import fetch_live_jobs

from src.live_job_matching import recommend_live_jobs

from src.s3_live_jobs import load_live_jobs_from_s3


# ==================================================
# 4. STREAMLIT PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="NextHorizon Workforce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 5. CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #f3f6fc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

h1 {
    color: #142d4e;
    font-weight: 800;
}

h2, h3 {
    color: #24476b;
    font-weight: 700;
}

[data-testid="stSidebar"] {
    background-color: #e8eff9;
    border-right: 1px solid #d5dfed;
}

[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #dce5f1;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(25, 55, 90, 0.05);
}

[data-testid="stMetricValue"] {
    color: #1769aa;
    font-weight: 750;
}

[data-testid="stMetricLabel"] {
    color: #52657d;
    font-weight: 600;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 8px;
    font-weight: 600;
    border: 1px solid #1769aa;
}

.stButton > button[kind="primary"] {
    background-color: #1769aa;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #dce5f1;
    border-radius: 10px;
}

div[data-baseweb="select"] > div {
    border-radius: 8px;
}

hr {
    border-color: #dce5f1;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 6. APPLICATION HEADER
# ==================================================

st.title("📊 NextHorizon Workforce Analytics")

st.subheader(
    "AI-Powered Job Recommendation & Career Guidance"
)

st.write(
    "Discover relevant job opportunities, analyze your skill gaps, "
    "receive personalized career roadmaps and explore engineering "
    "career guidance powered by AI."
)

st.caption(
    "Powered by Python | Machine Learning | FastAPI | SQL | "
    "AWS | Airflow | Streamlit"
)

st.divider()


# ==================================================
# 7. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🚀 NextHorizon Career Assistant")

    st.write(
        "Your personalized job market and career intelligence platform."
    )

    st.divider()

    st.subheader("Platform Features")

    st.markdown("""
    - AI Job Recommendations
    - Live Job Market Search
    - Skill Gap Analysis
    - Personalized Career Roadmap
    - Engineering Student Guidance
    - AI Workforce Assistant
    - Job Match Visualization
    - Downloadable Reports
    """)

    st.divider()

    st.caption("NextHorizon Workforce Analytics")

    st.caption(f"API: {API_BASE_URL}")


# ==================================================
# 8. LOAD JOB DATA
# ==================================================

@st.cache_data(show_spinner="Loading job dataset...")
def get_jobs():

    return load_job_data()


# ==================================================
# 9. LIVE JOB MARKET - ADZUNA API
# ==================================================

st.divider()

st.header("🌐 Live Job Market")

st.write(
    "Search current job listings fetched from the Adzuna API."
)

with st.form("live_job_search_form"):

    live_col1, live_col2 = st.columns(2)

    with live_col1:

        live_keyword = st.text_input(
            "Job keyword",
            value="Python",
            placeholder="Python, Data Analyst, SQL..."
        )

    with live_col2:

        live_location = st.text_input(
            "Job location",
            value="India",
            placeholder="India, Bangalore, Mumbai..."
        )

    fetch_button = st.form_submit_button(
        "🔍 Search Live Jobs",
        use_container_width=True
    )


if fetch_button:

    if not live_keyword.strip() or not live_location.strip():

        st.warning(
            "Please enter both keyword and location."
        )

    else:

        try:

            with st.spinner("Fetching live jobs from Adzuna..."):

                live_results = fetch_live_jobs(
                    query=live_keyword.strip(),
                    location=live_location.strip(),
                    results_per_page=50
                )

                live_records = []
                live_ai_records = []

                for job in live_results:

                    company_name = job.get(
                        "company", {}
                    ).get(
                        "display_name",
                        "Not available"
                    )

                    location_name = job.get(
                        "location", {}
                    ).get(
                        "display_name",
                        "Not available"
                    )

                    live_records.append({

                        "Job Title": job.get(
                            "title",
                            "Not available"
                        ),

                        "Company": company_name,

                        "Location": location_name,

                        "Minimum Salary": job.get("salary_min"),

                        "Maximum Salary": job.get("salary_max"),

                        "Posted Date": job.get("created"),

                        "Job URL": job.get("redirect_url"),

                        "Source": "Adzuna"
                    })

                    live_ai_records.append({

                        "job_id": str(job.get("id", "")),

                        "title": job.get("title", ""),

                        "company_name": company_name,

                        "location": location_name,

                        "job_description": job.get(
                            "description",
                            ""
                        ),

                        "job_uploaded": job.get("created", ""),

                        "minimum_salary": job.get("salary_min"),

                        "maximum_salary": job.get("salary_max"),

                        "job_url": job.get("redirect_url", ""),

                        "currency": "INR",

                        "source": "Adzuna"
                    })

                st.session_state["live_jobs"] = live_records

                st.session_state["live_ai_jobs"] = live_ai_records

                st.session_state["live_search_keyword"] = live_keyword

                st.session_state["live_search_location"] = live_location

                st.session_state.pop(
                    "live_ai_recommendations",
                    None
                )

                st.session_state.pop("live_ai_gaps", None)

                st.session_state.pop("live_ai_roadmap", None)

        except Exception as error:

            st.error(f"Live job search failed: {error}")


if "live_jobs" in st.session_state:

    live_df = pd.DataFrame(
        st.session_state["live_jobs"]
    )

    st.divider()

    if live_df.empty:

        st.warning(
            "No live jobs found. Try another keyword or location."
        )

    else:

        st.success(
            f"{len(live_df)} live jobs found!"
        )

        st.caption(
            f"Search: {st.session_state['live_search_keyword']} | "
            f"Location: {st.session_state['live_search_location']} | "
            "Source: Adzuna API"
        )

        st.dataframe(
            live_df,
            use_container_width=True,
            hide_index=True,
            column_config={

                "Job URL": st.column_config.LinkColumn(
                    "Apply / View Job",
                    display_text="Open Job"
                )

            }
        )

        st.download_button(

            "📥 Download Live Jobs CSV",

            data=live_df.to_csv(
                index=False
            ).encode("utf-8"),

            file_name="adzuna_live_jobs.csv",

            mime="text/csv"
        )


# ==================================================
# 10. LIVE AI JOB RECOMMENDATIONS
# ==================================================

st.divider()

st.header("🤖 Live AI Job Recommendations")

st.write(
    "Get AI-powered job recommendations, skill gap analysis "
    "and a career roadmap using freshly fetched Adzuna jobs "
    "or the latest AWS S3 dataset."
)


# ==================================================
# 10A. AIRFLOW + AWS S3 RECOMMENDATIONS
# ==================================================

st.subheader("☁️ Recommendations from Airflow + AWS S3")

st.caption(
    "Load the latest cleaned live jobs uploaded by the Airflow "
    "pipeline and generate recommendations using your skills."
)

with st.form("s3_live_ai_form"):

    s3_col1, s3_col2 = st.columns(2)

    with s3_col1:

        s3_user_skills = st.text_input(

            "Your skills for S3 recommendations",

            value="python, sql, excel, power bi",

            key="s3_live_skills"
        )

    with s3_col2:

        s3_preferred_role = st.selectbox(

            "Preferred role for S3 recommendations",

            [
                "Data Analyst",
                "Data Scientist",
                "Data Engineer",
                "Business Analyst",
                "Machine Learning Engineer",
                "AI Engineer",
                "Python Developer",
                "SQL Developer",
                "Power BI Developer",
                "BI Analyst",
                "Software Developer",
                "Cloud Data Engineer",
                "IoT Engineer",
                "Embedded Systems Engineer",
                "VLSI Design Engineer"
            ],

            key="s3_live_role"
        )

    s3_submit = st.form_submit_button(

        "☁️ Load Latest S3 Jobs & Generate AI Recommendations",

        use_container_width=True
    )


if s3_submit:

    skills = list(dict.fromkeys(

        normalize_skill(skill.strip())

        for skill in s3_user_skills.split(",")

        if skill.strip()

    ))

    if not skills:

        st.warning(
            "Please enter at least one skill."
        )

    else:

        try:

            with st.spinner(
                "Loading latest jobs from AWS S3 and running AI matching..."
            ):

                s3_jobs = load_live_jobs_from_s3()

                recommendations = recommend_live_jobs(

                    live_jobs=s3_jobs,

                    user_skills=skills,

                    preferred_role=s3_preferred_role
                )

                st.session_state["live_ai_jobs"] = (
                    s3_jobs.to_dict("records")
                )

                if recommendations.empty:

                    st.session_state.pop(
                        "live_ai_recommendations",
                        None
                    )

                    st.session_state.pop(
                        "live_ai_gaps",
                        None
                    )

                    st.session_state.pop(
                        "live_ai_roadmap",
                        None
                    )

                    st.warning(
                        f"No matching {s3_preferred_role} jobs were found "
                        "in the latest S3 dataset. Try another role or "
                        "refresh the live jobs through Airflow."
                    )

                else:

                    gaps = analyze_skill_gaps(

                        recommendations,

                        skills,

                        s3_preferred_role
                    )

                    roadmap = generate_career_roadmap(

                        gaps,

                        s3_preferred_role
                    )

                    st.session_state["live_ai_recommendations"] = (
                        recommendations
                    )

                    st.session_state["live_ai_gaps"] = gaps

                    st.session_state["live_ai_roadmap"] = roadmap

                    st.session_state["live_ai_profile"] = {

                        "skills": skills,

                        "role": s3_preferred_role
                    }

                    st.success(

                        f"Loaded {len(s3_jobs)} jobs from AWS S3. "

                        f"Generated {len(recommendations)} recommendations."
                    )

        except Exception as error:

            st.error(
                f"S3 live AI workflow failed: {error}"
            )


# ==================================================
# 10B. ADZUNA LIVE AI RECOMMENDATIONS
# ==================================================

st.info(
    "You can also generate recommendations directly from live Adzuna jobs."
)

available_roles = [

    "Data Analyst",
    "Data Scientist",
    "Data Engineer",
    "Business Analyst",
    "Machine Learning Engineer",
    "AI Engineer",
    "Python Developer",
    "SQL Developer",
    "Power BI Developer",
    "BI Analyst",
    "Software Developer",
    "Cloud Data Engineer",
    "IoT Engineer",
    "Embedded Systems Engineer",
    "VLSI Design Engineer"
]


with st.form("live_ai_recommendation_form"):

    live_ai_col1, live_ai_col2 = st.columns(2)

    with live_ai_col1:

        live_user_skills = st.text_input(

            "Your skills (comma separated)",

            value="python, sql, excel, power bi",

            key="live_ai_skills_input"
        )

    with live_ai_col2:

        live_preferred_role = st.selectbox(

            "Select preferred job role",

            available_roles,

            index=6,

            key="live_ai_role_input"
        )

    live_ai_submit = st.form_submit_button(

        "🚀 Generate Live AI Recommendations",

        use_container_width=True
    )


if live_ai_submit:

    skills = list(dict.fromkeys(

        normalize_skill(skill.strip())

        for skill in live_user_skills.split(",")

        if skill.strip()

    ))

    if not skills:

        st.warning(
            "Please enter at least one skill."
        )

    else:

        try:

            with st.spinner(
                "Fetching live jobs and analyzing them..."
            ):

                search_location = st.session_state.get(
                    "live_search_location",
                    "India"
                )

                live_results = fetch_live_jobs(

                    query=live_preferred_role,

                    location=search_location,

                    results_per_page=50
                )

                live_ai_records = []

                for job in live_results:

                    company = job.get("company") or {}

                    location = job.get("location") or {}

                    live_ai_records.append({

                        "job_id": str(job.get("id", "")),

                        "title": job.get("title", ""),

                        "company_name": company.get(
                            "display_name",
                            ""
                        ),

                        "location": location.get(
                            "display_name",
                            ""
                        ),

                        "job_description": job.get(
                            "description",
                            ""
                        ),

                        "job_uploaded": job.get("created", ""),

                        "minimum_salary": job.get("salary_min"),

                        "maximum_salary": job.get("salary_max"),

                        "job_url": job.get("redirect_url", ""),

                        "currency": "INR",

                        "source": "Adzuna"
                    })

                st.session_state["live_ai_jobs"] = live_ai_records

                st.session_state["live_search_keyword"] = (
                    live_preferred_role
                )

                st.session_state["live_search_location"] = (
                    search_location
                )

                live_ai_df = pd.DataFrame(live_ai_records)

                st.info(

                    f"Fetched {len(live_ai_df)} live jobs for "

                    f"{live_preferred_role} in {search_location}."
                )

                recommendations = recommend_live_jobs(

                    live_jobs=live_ai_df,

                    user_skills=skills,

                    preferred_role=live_preferred_role
                )

                if recommendations.empty:

                    st.session_state.pop(
                        "live_ai_recommendations",
                        None
                    )

                    st.session_state.pop(
                        "live_ai_gaps",
                        None
                    )

                    st.session_state.pop(
                        "live_ai_roadmap",
                        None
                    )

                    st.warning(
                        "No recommendations found. Try another job "
                        "search keyword or preferred role."
                    )

                else:

                    gaps = analyze_skill_gaps(

                        recommendations,

                        skills,

                        live_preferred_role
                    )

                    roadmap = generate_career_roadmap(

                        gaps,

                        live_preferred_role
                    )

                    st.session_state["live_ai_recommendations"] = (
                        recommendations
                    )

                    st.session_state["live_ai_gaps"] = gaps

                    st.session_state["live_ai_roadmap"] = roadmap

                    st.session_state["live_ai_profile"] = {

                        "skills": skills,

                        "role": live_preferred_role
                    }

                    st.success(
                        "Live AI analysis completed!"
                    )

        except Exception as error:

            st.error(
                f"Live AI analysis failed: {error}"
            )


# ==================================================
# 10C. DISPLAY LIVE AI ANALYSIS
# ==================================================

if "live_ai_recommendations" in st.session_state:

    recommendations = st.session_state[
        "live_ai_recommendations"
    ]

    gaps = st.session_state[
        "live_ai_gaps"
    ]

    roadmap = st.session_state[
        "live_ai_roadmap"
    ]

    profile = st.session_state[
        "live_ai_profile"
    ]

    st.subheader("📊 Live Recommendation Summary")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Recommended Jobs",
        len(recommendations)
    )

    metric2.metric(
        "Skill Gaps",
        int(
            (gaps["Skill_Status"] == "Skill Gap").sum()
        )
    )

    metric3.metric(
        "Preferred Role",
        profile["role"]
    )

    st.caption(
        "Candidate skills: " + ", ".join(profile["skills"])
    )

    st.subheader("🎯 AI Job Recommendations")

    display_recommendations = recommendations.copy()

    if "job_url" in display_recommendations.columns:

        display_recommendations["Apply Job"] = (
            display_recommendations["job_url"]
        )

        display_recommendations = display_recommendations.drop(
            columns=["job_url"]
        )

    st.dataframe(

        display_recommendations,

        use_container_width=True,

        hide_index=True,

        column_config={

            "Apply Job": st.column_config.LinkColumn(

                "Apply Job",

                display_text="🔗 Open Job",

                help="Open the original job posting"
            )

        }
    )

    st.download_button(

        "📥 Download Live AI Recommendations",

        data=recommendations.to_csv(
            index=False
        ).encode("utf-8"),

        file_name="live_ai_recommendations.csv",

        mime="text/csv",

        key="download_live_ai_recommendations"
    )

    st.subheader("📊 Live Skill Gap Analysis")

    st.dataframe(
        gaps,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(

        "📥 Download Live Skill Gap Report",

        data=gaps.to_csv(
            index=False
        ).encode("utf-8"),

        file_name="live_ai_skill_gaps.csv",

        mime="text/csv",

        key="download_live_ai_gaps"
    )

    st.subheader("🗺️ Live Career Roadmap")

    st.dataframe(
        roadmap,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(

        "📥 Download Live Career Roadmap",

        data=roadmap.to_csv(
            index=False
        ).encode("utf-8"),

        file_name="live_ai_career_roadmap.csv",

        mime="text/csv",

        key="download_live_ai_roadmap"
    )


# ==================================================
# 11. AI WORKFORCE ASSISTANT - FASTAPI INTEGRATION
# ==================================================

st.divider()

st.header("🤖 NextHorizon AI Workforce Assistant")

st.write(
    "Ask questions about job market trends, in-demand skills, "
    "job roles, locations, salary insights and engineering "
    "student career guidance."
)

st.caption(
    f"Powered by NextHorizon FastAPI | API: {API_BASE_URL}"
)


# --------------------------------------------------
# HELPER: DISPLAY STUDENT GUIDANCE
# --------------------------------------------------

def display_student_guidance(guidance):

    if not isinstance(guidance, dict):

        st.write(guidance)

        return

    title = guidance.get(
        "title",
        "Student Career Guidance"
    )

    answer = guidance.get(
        "answer",
        ""
    )

    st.subheader("🎓 " + str(title))

    if answer:

        st.write(answer)

    sections = guidance.get(
        "sections",
        []
    )

    if isinstance(sections, list):

        for index, section in enumerate(sections):

            if not isinstance(section, dict):

                continue

            heading = section.get(
                "heading",
                f"Guidance Section {index + 1}"
            )

            items = section.get(
                "items",
                []
            )

            with st.expander(
                str(heading),
                expanded=True
            ):

                if isinstance(items, list):

                    for item in items:

                        if isinstance(item, dict):

                            st.markdown(
                                f"- **{item.get('title', 'Topic')}:** "
                                f"{item.get('description', '')}"
                            )

                        else:

                            st.markdown(
                                f"- {item}"
                            )

                elif items:

                    st.write(items)

            if section.get("description"):

                st.write(
                    section["description"]
                )

    note = guidance.get("note")

    if note:

        st.info(note)

    # Show any additional structured information.
    excluded_keys = {
        "title",
        "answer",
        "sections",
        "note"
    }

    additional_data = {

        key: value

        for key, value in guidance.items()

        if key not in excluded_keys

    }

    if additional_data:

        with st.expander(
            "Additional Guidance Details"
        ):

            st.json(additional_data)


# --------------------------------------------------
# HELPER: DISPLAY AI ASSISTANT RESPONSE
# --------------------------------------------------

def display_ai_response(result):

    st.success(
        "Response received successfully!"
    )

    st.subheader(
        "💡 AI Assistant Response"
    )

    st.write(
        "**Your Question:**",
        result.get("question", "")
    )

    answer = result.get("answer")

    if isinstance(answer, dict):

        answer_type = answer.get("type", "")

        answer_data = answer.get("data")

        if answer_type:

            formatted_type = str(
                answer_type
            ).replace(
                "_",
                " "
            ).title()

            st.caption(
                "Analysis category: " + formatted_type
            )

        # Student guidance gets a dedicated UI.
        if (
            answer_type == "student_guidance"
            and isinstance(answer_data, dict)
        ):

            display_student_guidance(answer_data)

        # Job-market data returned as a list.
        elif isinstance(answer_data, list):

            if answer_data:

                st.dataframe(

                    pd.DataFrame(answer_data),

                    use_container_width=True,

                    hide_index=True
                )

                # Download result when it is tabular.
                response_df = pd.DataFrame(answer_data)

                st.download_button(

                    "📥 Download AI Analysis CSV",

                    data=response_df.to_csv(
                        index=False
                    ).encode("utf-8"),

                    file_name="ai_workforce_analysis.csv",

                    mime="text/csv",

                    key="download_ai_assistant_result"
                )

            else:

                st.info(
                    "No matching data found."
                )

        # Other structured response types.
        elif isinstance(answer_data, dict):

            st.json(answer_data)

        elif answer_data is not None:

            st.write(answer_data)

        else:

            st.json(answer)

    elif answer is not None:

        st.write(answer)

    else:

        st.json(result)


# --------------------------------------------------
# AI ASSISTANT FORM
# --------------------------------------------------

with st.form("workforce_assistant_form"):

    user_question = st.text_input(

        "Ask your question",

        placeholder=(
            "Example: Create a learning roadmap for an ECE second-year student."
        )
    )

    ask_button = st.form_submit_button(

        "🚀 Ask AI Workforce Assistant",

        use_container_width=True
    )


if ask_button:

    if not user_question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        try:

            with st.spinner(
                "Connecting to NextHorizon AI Workforce API..."
            ):

                api_response = requests.post(

                    f"{API_BASE_URL}/api/ask",

                    json={
                        "question": user_question.strip()
                    },

                    timeout=API_TIMEOUT
                )

                api_response.raise_for_status()

                result = api_response.json()

            display_ai_response(result)

        except requests.exceptions.Timeout:

            st.error(
                "The API request timed out. Please try again."
            )

        except requests.exceptions.HTTPError as error:

            st.error(
                f"API returned an HTTP error: {error}"
            )

            try:

                st.json(
                    api_response.json()
                )

            except ValueError:

                st.write(
                    api_response.text
                )

        except requests.exceptions.RequestException as error:

            st.error(
                f"Could not connect to the API: {error}"
            )

        except ValueError:

            st.error(
                "The API returned an invalid JSON response."
            )

        except Exception as error:

            st.error(
                f"Unexpected error: {error}"
            )

# ==================================================
# 12. CANDIDATE PROFILE INPUT
# ==================================================

st.divider()

# Professional Candidate Profile Section
with st.container(border=True):

    st.caption("PERSONALIZED CAREER INTELLIGENCE")

    st.title("👤 Candidate Profile")

    st.write(
        "Build your professional profile and discover job "
        "opportunities matched to your skills. Identify skill "
        "gaps and get a personalized career development roadmap."
    )

    st.divider()

    st.subheader("🎯 Build Your Career Profile")

    st.caption(
        "Enter your current skills and choose your preferred "
        "job role to generate personalized career insights."
    )

    with st.form("candidate_form"):

        skills_input = st.text_input(
            "Enter your technical skills",
            placeholder="Python, SQL, Excel, Power BI"
        )

        preferred_role = st.selectbox(
            "Select your preferred job role",
            [
                "Data Analyst",
                "Data Scientist",
                "Data Engineer",
                "Business Analyst",
                "Machine Learning Engineer",
                "AI Engineer",
                "Python Developer",
                "SQL Developer",
                "Power BI Developer",
                "BI Analyst",
                "Software Developer",
                "Cloud Data Engineer",
                "IoT Engineer",
                "Embedded Systems Engineer",
                "VLSI Design Engineer"
            ]
        )

        st.info(
            "💡 Tip: Enter multiple skills separated by commas "
            "for better job matching and skill-gap analysis."
        )

        submitted = st.form_submit_button(
            "🚀 Analyze My Career",
            use_container_width=True,
            type="primary"
        )

# ==================================================
# 13. PROCESS CANDIDATE INPUT
# ==================================================

if submitted:

    st.session_state.pop(
        "results",
        None
    )

    user_skills = list(dict.fromkeys(

        normalize_skill(skill.strip())

        for skill in skills_input.split(",")

        if skill.strip()

    ))

    if not user_skills:

        st.warning(
            "Please enter at least one skill."
        )

    else:

        try:

            with st.spinner(
                "Analyzing job records..."
            ):

                jobs_data = get_jobs()

                recommendations = recommend_jobs(

                    user_skills,

                    preferred_role,

                    jobs_data
                )

                if recommendations.empty:

                    st.warning(

                        f"No matching jobs found for {preferred_role}. "

                        "Try another role or update your skills."
                    )

                else:

                    top_jobs = recommendations.head(10).copy()

                    skill_gaps = analyze_skill_gaps(

                        top_jobs,

                        user_skills,

                        preferred_role
                    )

                    roadmap = generate_career_roadmap(

                        skill_gaps,

                        preferred_role
                    )

                    st.session_state["results"] = {

                        "jobs": top_jobs,

                        "gaps": skill_gaps,

                        "roadmap": roadmap,

                        "skills": user_skills,

                        "role": preferred_role
                    }

                    st.success(
                        "Your personalized career analysis is complete!"
                    )

        except Exception as error:

            st.error(
                f"Analysis failed: {error}"
            )


# ==================================================
# 14. DISPLAY CAREER DASHBOARD
# ==================================================

if "results" in st.session_state:

    results = st.session_state["results"]

    jobs = results["jobs"]

    gaps = results["gaps"]

    roadmap = results["roadmap"]

    user_skills = results["skills"]

    preferred_role = results["role"]

    st.divider()

    st.header(
        "🎯 Your Career Intelligence Dashboard"
    )

    st.write(
        f"Personalized analysis for your selected role: "
        f"**{preferred_role}**"
    )

    # --------------------------------------------------
    # CANDIDATE SUMMARY
    # --------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Your Skills",
            len(user_skills)
        )

    with col2:

        st.metric(
            "Recommended Jobs",
            len(jobs)
        )

    with col3:

        st.metric(
            "Preferred Role",
            preferred_role
        )

    st.write(
        "**Your Skills:**",
        ", ".join(user_skills)
    )

    # --------------------------------------------------
    # DASHBOARD TABS
    # --------------------------------------------------

    tab1, tab2, tab3 = st.tabs([

        "💼 Job Recommendations",

        "📊 Skill Gap Analysis",

        "🗺️ Career Roadmap"

    ])

    # ==================================================
    # TAB 1: JOB RECOMMENDATIONS
    # ==================================================

    with tab1:

        st.subheader(
            "Top Matching Job Opportunities"
        )

        filtered_jobs = jobs.copy()

        st.markdown(
            "### 🔎 Search and Filter Jobs"
        )

        if st.button(
            "Clear Filters",
            key="clear_job_filters"
        ):

            st.session_state["company_filter"] = (
                "All Companies"
            )

            st.session_state["location_filter"] = (
                "All Locations"
            )

            st.session_state["experience_filter"] = (
                "All Experience Levels"
            )

            st.rerun()

        def get_filter_options(
            data,
            column,
            all_label
        ):

            if column not in data.columns:

                return [all_label]

            values = sorted(

                data[column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()

            )

            return [all_label] + values

        filter_col1, filter_col2, filter_col3 = (
            st.columns(3)
        )

        with filter_col1:

            company_options = get_filter_options(

                jobs,

                "company_name",

                "All Companies"
            )

            selected_company = st.selectbox(

                "Company",

                company_options,

                key="company_filter"
            )

        with filter_col2:

            location_options = get_filter_options(

                jobs,

                "location",

                "All Locations"
            )

            selected_location = st.selectbox(

                "Location",

                location_options,

                key="location_filter"
            )

        with filter_col3:

            experience_options = get_filter_options(

                jobs,

                "experience",

                "All Experience Levels"
            )

            selected_experience = st.selectbox(

                "Experience",

                experience_options,

                key="experience_filter"
            )

        if selected_company != "All Companies":

            filtered_jobs = filtered_jobs[

                filtered_jobs["company_name"].astype(str)
                == selected_company

            ]

        if selected_location != "All Locations":

            filtered_jobs = filtered_jobs[

                filtered_jobs["location"].astype(str)
                == selected_location

            ]

        if selected_experience != "All Experience Levels":

            filtered_jobs = filtered_jobs[

                filtered_jobs["experience"].astype(str)
                == selected_experience

            ]

        st.divider()

        if filtered_jobs.empty:

            st.info(
                "No jobs match the selected filters."
            )

        else:

            st.metric(
                "Matching Jobs",
                len(filtered_jobs)
            )

            if "Match_Score" in filtered_jobs.columns:

                best_match = filtered_jobs[
                    "Match_Score"
                ].max()

                st.metric(
                    "Best Job Match",
                    f"{best_match:.2f}%"
                )

            display_columns = [

                "title",

                "company_name",

                "location",

                "experience",

                "Skill_Match_Score",

                "Text_Similarity_Score",

                "Match_Score"

            ]

            available_columns = [

                col

                for col in display_columns

                if col in filtered_jobs.columns

            ]

            display_jobs = filtered_jobs[
                available_columns
            ].rename(

                columns={

                    "title": "Job Title",

                    "company_name": "Company",

                    "location": "Location",

                    "experience": "Experience",

                    "Skill_Match_Score": "Skill Match (%)",

                    "Text_Similarity_Score": "Text Similarity (%)",

                    "Match_Score": "Overall Match (%)"

                }

            )

            st.dataframe(

                display_jobs,

                use_container_width=True,

                hide_index=True
            )

            st.divider()

            st.subheader(
                "📈 Job Match Score Comparison"
            )

            if "Match_Score" in filtered_jobs.columns:

                match_chart = filtered_jobs[

                    ["title", "Match_Score"]

                ].copy()

                match_chart = match_chart.rename(

                    columns={

                        "title": "Job Title",

                        "Match_Score": "Match Score (%)"

                    }

                )

                match_chart = match_chart.set_index(
                    "Job Title"
                )

                st.bar_chart(

                    match_chart,

                    x_label="Job Title",

                    y_label="Match Score (%)"
                )

    # ==================================================
    # TAB 2: SKILL GAP ANALYSIS
    # ==================================================

    with tab2:

        st.subheader(
            "Your Skill Gap Analysis"
        )

        if gaps.empty:

            st.info(
                "No skill-gap results are available."
            )

        else:

            st.dataframe(

                gaps,

                use_container_width=True,

                hide_index=True
            )

            if "Skill_Status" in gaps.columns:

                already_have = (

                    gaps["Skill_Status"] == "Already Have"

                ).sum()

                missing = (

                    gaps["Skill_Status"] == "Skill Gap"

                ).sum()

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "Skills You Have",
                        int(already_have)
                    )

                with col2:

                    st.metric(
                        "Skills to Improve",
                        int(missing)
                    )

            st.divider()

            st.subheader(
                "📊 Skill Demand Analysis"
            )

            if (
                "Jobs_Requiring_Skill" in gaps.columns
                and "Skill" in gaps.columns
            ):

                skill_chart = gaps[

                    ["Skill", "Jobs_Requiring_Skill"]

                ].copy()

                skill_chart["Jobs_Requiring_Skill"] = (
                    pd.to_numeric(

                        skill_chart["Jobs_Requiring_Skill"],

                        errors="coerce"

                    ).fillna(0)
                )

                skill_chart = skill_chart.set_index(
                    "Skill"
                )

                st.bar_chart(

                    skill_chart,

                    x_label="Skill",

                    y_label="Number of Recommended Jobs"
                )

    # ==================================================
    # TAB 3: CAREER ROADMAP
    # ==================================================

    with tab3:

        st.subheader(
            "Your Personalized Learning Roadmap"
        )

        if roadmap.empty:

            st.info(
                "No additional learning roadmap was generated "
                "for the current profile."
            )

        else:

            st.dataframe(

                roadmap,

                use_container_width=True,

                hide_index=True
            )

            if "Priority" in roadmap.columns:

                st.divider()

                st.subheader(
                    "🎯 Learning Priority Chart"
                )

                if "Skill" in roadmap.columns:

                    priority_chart = roadmap[

                        ["Skill", "Priority"]

                    ].copy()

                    priority_chart["Priority"] = (
                        pd.to_numeric(

                            priority_chart["Priority"],

                            errors="coerce"

                        )
                    )

                    priority_chart = priority_chart.dropna(
                        subset=["Priority"]
                    )

                    if not priority_chart.empty:

                        priority_chart[
                            "Learning Priority Score"
                        ] = (

                            priority_chart["Priority"].max()

                            + 1

                            - priority_chart["Priority"]

                        )

                        priority_chart = priority_chart[

                            ["Skill", "Learning Priority Score"]

                        ].set_index("Skill")

                        st.bar_chart(

                            priority_chart,

                            x_label="Skill",

                            y_label="Learning Priority Score"
                        )

                        st.caption(
                            "Higher chart values represent higher learning priority."
                        )

    # ==================================================
    # 15. DOWNLOAD CAREER REPORTS
    # ==================================================

    st.divider()

    st.header(
        "📥 Download Your Career Reports"
    )

    st.write(
        "Download your personalized job recommendations, "
        "skill gap analysis and career learning roadmap."
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.download_button(

            label="📄 Download Job Recommendations",

            data=filtered_jobs.to_csv(
                index=False
            ).encode("utf-8"),

            file_name="job_recommendations.csv",

            mime="text/csv",

            use_container_width=True
        )

    with col2:

        st.download_button(

            label="📊 Download Skill Gap Report",

            data=gaps.to_csv(
                index=False
            ).encode("utf-8"),

            file_name="skill_gap_report.csv",

            mime="text/csv",

            use_container_width=True
        )

    with col3:

        st.download_button(

            label="🗺️ Download Career Roadmap",

            data=roadmap.to_csv(
                index=False
            ).encode("utf-8"),

            file_name="career_roadmap.csv",

            mime="text/csv",

            use_container_width=True
        )


# ==================================================
# 16. FOOTER
# ==================================================

st.divider()

st.caption(
    "NextHorizon Workforce Analytics | "
    "Python | Machine Learning | SQL | "
    "FastAPI | AWS | Apache Airflow | Streamlit"
)

# ==================================================
# END OF APPLICATION
# ==================================================
