
import logging
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent.workforce_agent import (
    load_jobs,
    answer_query,
    top_skills,
    top_locations,
    top_roles,
    salary_insights
)

from src.job_matching import (
    load_user_profile,
    load_job_data,
    recommend_jobs
)

from src.skill_gap_analysis import analyze_skill_gaps

from src.career_roadmap import generate_career_roadmap


# ==========================================
# LOGGING
# ==========================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("NextHorizon")


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="NextHorizon AI Workforce Agent",
    description=(
        "AI-powered job market analytics, "
        "candidate recommendations, skill gap analysis "
        "and career roadmap API."
    ),
    version="1.4.0"
)


# ==========================================
# REQUEST MODELS
# ==========================================

class Question(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Enter your job market question."
    )


class CandidateProfile(BaseModel):
    skills: list[str] = Field(
        ...,
        min_length=1,
        description="Candidate skills."
    )

    preferred_role: str = Field(
        ...,
        min_length=1,
        description="Preferred job role."
    )


# ==========================================
# DATASET CACHING
# ==========================================

@lru_cache(maxsize=1)
def get_cached_agent_jobs():
    return load_jobs()


@lru_cache(maxsize=1)
def get_cached_matching_jobs():
    return load_job_data()


# ==========================================
# ANALYTICS CACHING
# ==========================================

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
def get_cached_answer(question):
    return answer_query(question)


# ==========================================
# CANDIDATE ANALYSIS ENGINE
# ==========================================

@lru_cache(maxsize=64)
def calculate_candidate_analysis(
    skills_key,
    preferred_role
):

    logger.info("Starting candidate analysis")

    user_skills = list(skills_key)

    # Step 1: Load matching jobs

    jobs = get_cached_matching_jobs()

    logger.info(
        "Loaded matching jobs: %s",
        len(jobs)
    )

    # Step 2: Generate job recommendations

    recommendations = recommend_jobs(
        user_skills,
        preferred_role,
        jobs
    )

    logger.info(
        "Generated recommendations: %s",
        len(recommendations)
    )

    # Step 3: Generate skill gap analysis
    # IMPORTANT:
    # analyze_skill_gaps expects:
    # recommendations, user_skills, preferred_role

    skill_gaps = analyze_skill_gaps(
        recommendations,
        user_skills,
        preferred_role
    )

    logger.info(
        "Skill gap analysis completed: %s skills",
        len(skill_gaps)
    )

    # Step 4: Generate career roadmap

    roadmap = generate_career_roadmap(
        skill_gaps,
        preferred_role
    )

    logger.info(
        "Career roadmap completed: %s steps",
        len(roadmap)
    )

    return (
        recommendations,
        skill_gaps,
        roadmap
    )


# ==========================================
# CANDIDATE PROFILE PROCESSING
# ==========================================

def get_candidate_analysis(
    skills=None,
    preferred_role=None
):

    # Load default candidate profile if needed

    if skills is None or preferred_role is None:

        default_skills, default_role = load_user_profile()

        if skills is None:
            skills = default_skills

        if preferred_role is None:
            preferred_role = default_role

    # Normalize skills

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

    # Run cached analysis

    (
        recommendations,
        skill_gaps,
        roadmap
    ) = calculate_candidate_analysis(
        tuple(normalized_skills),
        preferred_role.lower()
    )

    return (
        normalized_skills,
        preferred_role,
        recommendations,
        skill_gaps,
        roadmap
    )


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to NextHorizon AI Workforce Agent",
        "version": "1.4.0",
        "status": "running",
        "documentation": "/docs"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    try:

        jobs = get_cached_agent_jobs()

        return {
            "status": "healthy",
            "dataset_loaded": True,
            "total_jobs": len(jobs)
        }

    except Exception:

        logger.exception("Health check failed")

        raise HTTPException(
            status_code=500,
            detail="Dataset health check failed."
        )


# ==========================================
# ASK AI WORKFORCE AGENT
# ==========================================

@app.post("/api/ask")
def ask_agent(payload: Question):

    try:

        result = get_cached_answer(
            payload.question.strip()
        )

        return {
            "status": "success",
            "question": payload.question,
            "answer": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Question processing failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the question."
        )


# ==========================================
# TOP SKILLS
# ==========================================

@app.get("/api/skills")
def skills_analysis():

    try:

        return {
            "status": "success",
            "top_skills": list(get_cached_skills())
        }

    except Exception:

        logger.exception("Skills analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve skills analysis."
        )


# ==========================================
# TOP LOCATIONS
# ==========================================

@app.get("/api/locations")
def locations_analysis():

    try:

        return {
            "status": "success",
            "top_locations": list(get_cached_locations())
        }

    except Exception:

        logger.exception("Location analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve location analysis."
        )


# ==========================================
# TOP JOB ROLES
# ==========================================

@app.get("/api/roles")
def roles_analysis():

    try:

        return {
            "status": "success",
            "top_roles": list(get_cached_roles())
        }

    except Exception:

        logger.exception("Role analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve role analysis."
        )


# ==========================================
# SALARY INSIGHTS
# ==========================================


@app.get("/api/salary")
def salary_analysis():
    try:
        salary_data = get_cached_salary()

        return {
            "status": "success",
            "salary_insights": salary_data
        }

    except Exception:
        logger.exception("Salary analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve salary insights."
        )


# ==========================================
# JOB RECOMMENDATIONS
# ==========================================

@app.get("/api/recommendations")
def job_recommendations():

    try:

        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap
        ) = get_candidate_analysis()

        columns = [
            "title",
            "company_name",
            "location",
            "Match_Score"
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
                "preferred_role": role
            },

            "total_recommendations": len(jobs),

            "recommendations": jobs[
                columns
            ].head(10).to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Job recommendation failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate job recommendations."
        )


# ==========================================
# SKILL GAP ANALYSIS
# ==========================================

@app.get("/api/skill-gap")
def skill_gap():

    try:

        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap
        ) = get_candidate_analysis()

        return {
            "status": "success",

            "candidate_skills": skills,

            "preferred_role": role,

            "total_skills_identified": len(skill_gaps),

            "skills_already_have": int(
                (
                    skill_gaps["Skill_Status"]
                    == "Already Have"
                ).sum()
            ),

            "missing_skills": int(
                (
                    skill_gaps["Skill_Status"]
                    == "Skill Gap"
                ).sum()
            ),

            "skill_gap_analysis": skill_gaps.to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Skill gap analysis failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to perform skill gap analysis."
        )


# ==========================================
# CAREER ROADMAP
# ==========================================

@app.get("/api/career-roadmap")
def career_roadmap():

    try:

        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap
        ) = get_candidate_analysis()

        return {
            "status": "success",

            "preferred_role": role,

            "total_learning_steps": len(roadmap),

            "career_roadmap": roadmap.to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Career roadmap failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate career roadmap."
        )


# ==========================================
# COMPLETE CANDIDATE ANALYSIS
# ==========================================

@app.post("/api/candidate-analysis")
def candidate_analysis(payload: CandidateProfile):

    try:

        logger.info(
            "Candidate analysis requested for role: %s",
            payload.preferred_role
        )

        (
            skills,
            role,
            jobs,
            skill_gaps,
            roadmap
        ) = get_candidate_analysis(
            payload.skills,
            payload.preferred_role
        )

        columns = [
            "title",
            "company_name",
            "location",
            "Match_Score"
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
                "preferred_role": role
            },

            "total_recommendations": len(jobs),

            "recommendations": jobs[
                columns
            ].head(10).to_dict(
                orient="records"
            ),

            "total_skills_identified": len(
                skill_gaps
            ),

            "skills_already_have": int(
                (
                    skill_gaps["Skill_Status"]
                    == "Already Have"
                ).sum()
            ),

            "missing_skills": int(
                (
                    skill_gaps["Skill_Status"]
                    == "Skill Gap"
                ).sum()
            ),

            "skill_gap_analysis": skill_gaps.to_dict(
                orient="records"
            ),

            "total_learning_steps": len(
                roadmap
            ),

            "career_roadmap": roadmap.to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Unexpected candidate analysis error"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "An internal error occurred "
                "during candidate analysis. "
                "Check server logs for details."
            )
        )


# ==========================================
# CACHE INFORMATION
# ==========================================

@app.get("/api/cache-info")
def cache_info():

    return {

        "dataset_cache": {

            "agent_jobs": (
                get_cached_agent_jobs.cache_info()._asdict()
            ),

            "matching_jobs": (
                get_cached_matching_jobs.cache_info()._asdict()
            )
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
            )
        },

        "candidate_cache": (
            calculate_candidate_analysis.cache_info()._asdict()
        )
    }
