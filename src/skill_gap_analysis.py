import pandas as pd
import os
import json

from src.career_roadmap import ROLE_SKILLS

OUTPUT_PATH = "outputs/skill_gap.csv"


def normalize_skill(skill):
    skill = str(skill).strip().lower()

    aliases = {
        "powerbi": "power bi",
        "power-bi": "power bi",
        "ms excel": "excel",
        "microsoft excel": "excel",
        "machine-learning": "machine learning",
        "ml": "machine learning",
        "structured query language": "sql",
        "python programming": "python"
    }

    return aliases.get(skill, skill)


def extract_skills(text):
    if pd.isna(text):
        return []

    skills = str(text).lower().split(",")

    return [
        normalize_skill(skill)
        for skill in skills
        if skill.strip()
    ]


def analyze_skill_gaps(
    recommendations,
    user_skills,
    preferred_role=None
):
    user_skills = {
        normalize_skill(skill)
        for skill in user_skills
    }

    # Apply role-specific skill filtering
    allowed_skills = None

    if preferred_role:
        role_key = preferred_role.strip().lower()

        if role_key in ROLE_SKILLS:
            allowed_skills = {
                normalize_skill(skill)
                for skill in ROLE_SKILLS[role_key]
            }

    skill_counts = {}

    for _, job in recommendations.iterrows():

        required_skills = set(
            extract_skills(job.get("tags_and_skills", ""))
        )

        if allowed_skills is not None:
            required_skills = required_skills.intersection(
                allowed_skills
            )

        for skill in required_skills:
            skill_counts[skill] = (
                skill_counts.get(skill, 0) + 1
            )

    rows = []

    for skill, count in skill_counts.items():

        status = (
            "Already Have"
            if skill in user_skills
            else "Skill Gap"
        )

        rows.append({
            "Skill": skill.title(),
            "Jobs_Requiring_Skill": count,
            "Skill_Status": status
        })

    result = pd.DataFrame(
        rows,
        columns=[
            "Skill",
            "Jobs_Requiring_Skill",
            "Skill_Status"
        ]
    )

    if not result.empty:
        result = result.sort_values(
            by="Jobs_Requiring_Skill",
            ascending=False
        )

    return result


def main():

    print("=" * 50)
    print("DYNAMIC SKILL GAP ANALYSIS")
    print("=" * 50)

    recommendations = pd.read_csv(
        "outputs/job_recommendations.csv"
    )

    with open(
        "config/user_profile.json",
        "r",
        encoding="utf-8"
    ) as file:
        profile = json.load(file)

    user_skills = profile.get("skills", [])
    preferred_role = profile.get("preferred_role")

    if not user_skills:
        raise ValueError("Candidate skills are missing.")

    result = analyze_skill_gaps(
        recommendations,
        user_skills,
        preferred_role
    )

    os.makedirs("outputs", exist_ok=True)

    result.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nCANDIDATE SKILLS:")
    print(", ".join(user_skills))

    print("\nPREFERRED ROLE:")
    print(preferred_role)

    print("\nSKILL GAP RESULTS:")
    print(result.to_string(index=False))

    print("\nSkill gap analysis completed!")
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
