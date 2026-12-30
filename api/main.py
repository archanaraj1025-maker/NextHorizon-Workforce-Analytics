

import logging
from functools import lru_cache
from typing import Any

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from agent.workforce_agent import (
    load_jobs,
    answer_query,
    top_skills,
    top_locations,
    top_roles,
    salary_insights,
)

from src.job_matching import (
    load_user_profile,
    load_job_data,
    recommend_jobs,
)

from src.skill_gap_analysis import analyze_skill_gaps
from src.career_roadmap import generate_career_roadmap


# =====================================================
# APPLICATION CONFIGURATION
# =====================================================

APP_VERSION = "1.5.0"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("NextHorizon")


# =====================================================
# SWAGGER API TAGS
# =====================================================

API_TAGS = [
    {
        "name": "General",
        "description": "API welcome information and service health.",
    },
    {
        "name": "AI Workforce Agent",
        "description": (
            "Ask questions about job-market analytics, "
            "engineering student guidance, learning roadmaps, "
            "skills, careers and placements."
        ),
    },
    {
        "name": "Job Market Analytics",
        "description": (
            "Explore in-demand skills, job locations, "
            "job roles and salary insights."
        ),
    },
    {
        "name": "Candidate Analysis",
        "description": (
            "Get job recommendations, skill-gap analysis "
            "and a personalized career roadmap."
        ),
    },
    {
        "name": "System Monitoring",
        "description": "View API caching and performance information.",
    },
]


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="NextHorizon AI Workforce Agent API",
    summary="AI-powered workforce analytics and career guidance platform.",
    description="""
## Welcome to NextHorizon AI Workforce Agent

NextHorizon is a workforce analytics and career guidance platform.

It combines job-market insights, candidate analysis and structured
career guidance through a collection of REST API endpoints.

### Key Features

- **AI Workforce Assistant:** Ask questions about jobs, skills,
  salaries, career paths and engineering student learning.
- **Student Career Guidance:** Explore year-wise learning roadmaps,
  programming, DSA, AI/ML, projects and placement preparation.
- **Job Market Analytics:** Discover trending skills, locations,
  job roles and salary insights.
- **Job Recommendations:** Find jobs based on candidate skills
  and preferred roles.
- **Skill Gap Analysis:** Identify existing and missing skills.
- **Career Roadmap:** Get structured learning recommendations.

### Getting Started

1. Open `GET /health` to verify API and dataset status.
2. Use `POST /api/ask` to ask the AI Workforce Assistant a question.
3. Use `POST /api/candidate-analysis` for personalized candidate analysis.
4. Explore the available endpoints below.

### API Documentation

- Interactive Swagger UI: `/docs`
- Alternative API documentation: `/redoc`
- OpenAPI JSON: `/openapi.json`
    """,
    version=APP_VERSION,
    openapi_tags=API_TAGS,
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "NextHorizon Workforce Analytics",
        "url": "https://github.com/archanaraj1025-maker/NextHorizon-Workforce-Analytics",
    },
    license_info={
        "name": "MIT",
    },
)


# =====================================================
# REQUEST MODELS
# =====================================================

class Question(BaseModel):
    """
    Request model for the AI Workforce Assistant.
    """

    question: str = Field(
        ...,
        min_length=1,
        description="Question for the NextHorizon AI Workforce Assistant.",
        examples=[
            "What are the top 5 skills in demand?",
            "Create a roadmap for engineering first-year students.",
            "Give me an AI and machine learning learning sequence.",
            "What skills are required for a data analyst?",
        ],
    )


class CandidateProfile(BaseModel):
    """
    Request model for personalized candidate analysis.
    """

    skills: list[str] = Field(
        ...,
        min_length=1,
        description="List of technical and professional skills possessed by the candidate.",
        examples=[
            ["Python", "SQL", "Excel", "Power BI"]
        ],
    )

    preferred_role: str = Field(
        ...,
        min_length=1,
        description="The job role the candidate wants to target.",
        examples=[
            "Data Analyst",
            "Data Scientist",
            "Python Developer",
        ],
    )


# =====================================================
# DATASET CACHING
# =====================================================

@lru_cache(maxsize=1)
def get_cached_agent_jobs():
    """
    Load and cache the workforce analytics dataset.
    """
    logger.info("Loading agent dataset...")
    return load_jobs()


@lru_cache(maxsize=1)
def get_cached_matching_jobs():
    """
    Load and cache the job-matching dataset.
    """
    logger.info("Loading job matching dataset...")
    return load_job_data()


# =====================================================
# ANALYTICS CACHING
# =====================================================

@lru_cache(maxsize=1)
def get_cached_skills():
    return tuple(top_skills())


@lru_cache(maxsize=1)
def get_cached_locations():
    return tuple(top_locations())


@lru_cache(maxsize=1)
def get_cached_roles():
    return tuple(top_roles())


@lru_cache(maxsize=1)
def get_cached_salary():
    return salary_insights()


@lru_cache(maxsize=64)
def get_cached_answer(question: str):
    """
    Cache repeated AI Workforce Assistant questions.
    """
    return answer_query(question)


# =====================================================
# CANDIDATE ANALYSIS ENGINE
# =====================================================

@lru_cache(maxsize=64)
def calculate_candidate_analysis(
    skills_key: tuple,
    preferred_role: str,
):
    """
    Generate job recommendations, skill gaps and career roadmap.
    Results are cached for repeated candidate requests.
    """

    logger.info(
        "Starting candidate analysis for role: %s",
        preferred_role,
    )

    user_skills = list(skills_key)

    # Step 1: Load job dataset
    jobs = get_cached_matching_jobs()

    logger.info(
        "Loaded matching jobs: %s",
        len(jobs),
    )

    # Step 2: Generate job recommendations
    recommendations = recommend_jobs(
        user_skills,
        preferred_role,
        jobs,
    )

    logger.info(
        "Generated recommendations: %s",
        len(recommendations),
    )

    # Step 3: Generate skill gap analysis
    skill_gaps = analyze_skill_gaps(
        recommendations,
        user_skills,
        preferred_role,
    )

    logger.info(
        "Skill gap analysis completed: %s skills",
        len(skill_gaps),
    )

    # Step 4: Generate career roadmap
    roadmap = generate_career_roadmap(
        skill_gaps,
        preferred_role,
    )

    logger.info(
        "Career roadmap completed: %s steps",
        len(roadmap),
    )

    return (
        recommendations,
        skill_gaps,
        roadmap,
    )


# =====================================================
# CANDIDATE PROFILE PROCESSING
# =====================================================

def get_candidate_analysis(
    skills=None,
    preferred_role=None,
):
    """
    Normalize candidate profile and run cached analysis.

    If no profile is supplied, use the default user profile.
    """

    if skills is None or preferred_role is None:
        default_skills, default_role = load_user_profile()

        if skills is None:
            skills = default_skills

        if preferred_role is None:
            preferred_role = default_role

    normalized_skills = sorted({
        str(skill).strip().lower()
        for skill in skills
        if skill is not None and str(skill).strip()
    })

    preferred_role = str(preferred_role).strip()

    if not normalized_skills:
        raise ValueError(
            "Please enter at least one valid skill."
        )

    if not preferred_role:
        raise ValueError(
            "Please enter a preferred job role."
        )

    (
        recommendations,
        skill_gaps,
        roadmap,
    ) = calculate_candidate_analysis(
        tuple(normalized_skills),
        preferred_role.lower(),
    )

    return (
        normalized_skills,
        preferred_role,
        recommendations,
        skill_gaps,
        roadmap,
    )


# =====================================================
# ROOT ENDPOINT
# =====================================================

@app.get(
    "/",
    tags=["General"],
    summary="API welcome information",
    description="Returns the API name, version, running status and documentation location.",
)
def home():
    return {
        "message": "Welcome to NextHorizon AI Workforce Agent",
        "version": APP_VERSION,
        "status": "running",
        "documentation": "/docs",
        "alternative_documentation": "/redoc",
    }


# =====================================================
# HEALTH CHECK
# =====================================================

@app.get(
    "/health",
    tags=["General"],
    summary="Check API health",
    description=(
        "Checks whether the API is running and whether "
        "the workforce analytics dataset can be loaded."
    ),
    responses={
        200: {
            "description": "API and dataset are healthy.",
        },
        500: {
            "description": "Dataset health check failed.",
        },
    },
)
def health_check():

    try:
        jobs = get_cached_agent_jobs()

        return {
            "status": "healthy",
            "dataset_loaded": True,
            "total_jobs": len(jobs),
            "version": APP_VERSION,
        }

    except Exception:
        logger.exception("Health check failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Dataset health check failed.",
        )


# =====================================================
# AI WORKFORCE ASSISTANT
# =====================================================

@app.post(
    "/api/ask",
    tags=["AI Workforce Agent"],
    summary="Ask the AI Workforce Assistant",
    description="""
Ask questions about workforce analytics and career guidance.

Supported topics include:

- In-demand job skills
- Job roles and locations
- Salary insights
- Engineering student learning roadmaps
- Programming languages and DSA
- AI and machine learning learning paths
- Projects, internships and placement preparation

Example question:

`Create a learning roadmap for an ECE second-year student.`
    """,
    response_description="Structured answer generated by the AI Workforce Assistant.",
    responses={
        200: {
            "description": "Question processed successfully.",
        },
        400: {
            "description": "Invalid question.",
        },
        500: {
            "description": "Question processing failed.",
        },
    },
)
def ask_agent(payload: Question):

    question = payload.question.strip()

    if not question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty.",
        )

    try:
        result = get_cached_answer(question)

        return {
            "status": "success",
            "question": question,
            "answer": result,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception:
        logger.exception("Question processing failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process the question.",
        )


# =====================================================
# TOP SKILLS
# =====================================================

@app.get(
    "/api/skills",
    tags=["Job Market Analytics"],
    summary="Get top in-demand skills",
    description="Returns the most in-demand skills identified from the job dataset.",
)
def skills_analysis():

    try:
        return {
            "status": "success",
            "top_skills": list(get_cached_skills()),
        }

    except Exception:
        logger.exception("Skills analysis failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve skills analysis.",
        )


# =====================================================
# TOP LOCATIONS
# =====================================================

@app.get(
    "/api/locations",
    tags=["Job Market Analytics"],
    summary="Get top job locations",
    description="Returns locations with job opportunities in the dataset.",
)
def locations_analysis():

    try:
        return {
            "status": "success",
            "top_locations": list(get_cached_locations()),
        }

    except Exception:
        logger.exception("Location analysis failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve location analysis.",
        )


# =====================================================
# TOP JOB ROLES
# =====================================================

@app.get(
    "/api/roles",
    tags=["Job Market Analytics"],
    summary="Get top job roles",
    description="Returns the most frequently occurring job roles in the dataset.",
)
def roles_analysis():

    try:
        return {
            "status": "success",
            "top_roles": list(get_cached_roles()),
        }

    except Exception:
        logger.exception("Role analysis failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve role analysis.",
        )


# =====================================================
# SALARY INSIGHTS
# =====================================================

@app.get(
    "/api/salary",
    tags=["Job Market Analytics"],
    summary="Get salary insights",
    description="Returns salary insights calculated from the available job dataset.",
)
def salary_analysis():

    try:
        salary_data = get_cached_salary()

        return {
            "status": "success",
            "salary_insights": salary_data,
        }

    except Exception:
        logger.exception("Salary analysis failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve salary insights.",
        )


# =====================================================
# JOB RECOMMENDATIONS
# =====================================================

@app.get(
    "/api/recommendations",
    tags=["Candidate Analysis"],
    summary="Get personalized job recommendations",
    description="""
Generates job recommendations using the default candidate profile.

Returns the candidate profile, total recommendation count
and the top 10 matching jobs.
    """,
)
def job_recommendations():

    try:
        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap,
        ) = get_candidate_analysis()

        columns = [
            "title",
            "company_name",
            "location",
            "Match_Score",
        ]

        missing_columns = [
            column for column in columns
            if column not in jobs.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing recommendation columns: {missing_columns}"
            )

        return {
            "status": "success",
            "candidate_profile": {
                "skills": skills,
                "preferred_role": role,
            },
            "total_recommendations": len(jobs),
            "recommendations": jobs[columns].head(10).to_dict(
                orient="records"
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception:
        logger.exception("Job recommendation failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate job recommendations.",
        )


# =====================================================
# SKILL GAP ANALYSIS
# =====================================================

@app.get(
    "/api/skill-gap",
    tags=["Candidate Analysis"],
    summary="Analyze candidate skill gaps",
    description="""
Compares the default candidate's skills with skills required
for matching job opportunities.

Returns skills already possessed and missing skills.
    """,
)
def skill_gap():

    try:
        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap,
        ) = get_candidate_analysis()

        return {
            "status": "success",
            "candidate_skills": skills,
            "preferred_role": role,
            "total_skills_identified": len(skill_gaps),
            "skills_already_have": int(
                (
                    skill_gaps["Skill_Status"] == "Already Have"
                ).sum()
            ),
            "missing_skills": int(
                (
                    skill_gaps["Skill_Status"] == "Skill Gap"
                ).sum()
            ),
            "skill_gap_analysis": skill_gaps.to_dict(
                orient="records"
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception:
        logger.exception("Skill gap analysis failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to perform skill gap analysis.",
        )


# =====================================================
# CAREER ROADMAP
# =====================================================

@app.get(
    "/api/career-roadmap",
    tags=["Candidate Analysis"],
    summary="Generate a career roadmap",
    description="""
Generates a learning roadmap for the default candidate profile
and its preferred job role.
    """,
)
def career_roadmap():

    try:
        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap,
        ) = get_candidate_analysis()

        return {
            "status": "success",
            "preferred_role": role,
            "total_learning_steps": len(roadmap),
            "career_roadmap": roadmap.to_dict(
                orient="records"
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except Exception:
        logger.exception("Career roadmap failed")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate career roadmap.",
        )


# =====================================================
# COMPLETE CANDIDATE ANALYSIS
# =====================================================

@app.post(
    "/api/candidate-analysis",
    tags=["Candidate Analysis"],
    summary="Perform complete candidate analysis",
    description="""
Performs a complete candidate analysis using the supplied skills
and preferred job role.

The response includes:

1. Candidate profile
2. Matching job recommendations
3. Skill-gap analysis
4. Career learning roadmap

Example:

Skills: Python, SQL, Excel, Power BI

Preferred role: Data Analyst
    """,
    response_description="Complete candidate analysis report.",
    responses={
        200: {
            "description": "Candidate analysis completed successfully.",
        },
        400: {
            "description": "Invalid candidate profile.",
        },
        500: {
            "description": "Candidate analysis failed.",
        },
    },
)
def candidate_analysis(payload: CandidateProfile):

    try:
        logger.info(
            "Candidate analysis requested for role: %s",
            payload.preferred_role,
        )

        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap,
        ) = get_candidate_analysis(
            payload.skills,
            payload.preferred_role,
        )

        columns = [
            "title",
            "company_name",
            "location",
            "Match_Score",
        ]

        missing_columns = [
            column for column in columns
            if column not in jobs.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing recommendation columns: {missing_columns}"
            )

        return {
            "status": "success",

            "candidate_profile": {
                "skills": skills,
                "preferred_role": role,
            },

            "total_recommendations": len(jobs),

            "recommendations": jobs[columns].head(10).to_dict(
                orient="records"
            ),

            "total_skills_identified": len(skill_gaps),

            "skills_already_have": int(
                (
                    skill_gaps["Skill_Status"] == "Already Have"
                ).sum()
            ),

            "missing_skills": int(
                (
                    skill_gaps["Skill_Status"] == "Skill Gap"
                ).sum()
            ),

            "skill_gap_analysis": skill_gaps.to_dict(
                orient="records"
            ),

            "total_learning_steps": len(roadmap),

            "career_roadmap": roadmap.to_dict(
                orient="records"
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Unexpected candidate analysis error"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "An internal error occurred during candidate analysis. "
                "Check server logs for details."
            ),
        )


# =====================================================
# CACHE INFORMATION
# =====================================================

@app.get(
    "/api/cache-info",
    tags=["System Monitoring"],
    summary="View API cache information",
    description="""
Returns cache statistics for datasets, analytics, AI answers
and candidate analysis.

Useful for monitoring repeated requests and cache performance.
    """,
)
def cache_info():

    return {
        "dataset_cache": {
            "agent_jobs": (
                get_cached_agent_jobs.cache_info()._asdict()
            ),
            "matching_jobs": (
                get_cached_matching_jobs.cache_info()._asdict()
            ),
        },

        "analytics_cache": {
            "skills": (
                get_cached_skills.cache_info()._asdict()
            ),
            "locations": (
                get_cached_locations.cache_info()._asdict()
            ),
            "roles": (
                get_cached_roles.cache_info()._asdict()
            ),
            "salary": (
                get_cached_salary.cache_info()._asdict()
            ),
            "answers": (
                get_cached_answer.cache_info()._asdict()
            ),
        },

        "candidate_cache": (
            calculate_candidate_analysis.cache_info()._asdict()
        ),
    }
