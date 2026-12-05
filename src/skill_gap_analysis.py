import pandas as pd
import os
import re

RECOMMENDATION_PATH = "outputs/job_recommendations.csv"
OUTPUT_PATH = "outputs/skill_gap.csv"

def normalize_skill(skill):
    skill = str(skill).strip().lower()

    aliases = {
        "powerbi": "power bi",
        "ms excel": "excel",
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


def main():
    print("Loading job recommendations...")

    jobs = pd.read_csv(RECOMMENDATION_PATH)

    print(f"Recommended jobs loaded: {len(jobs)}")

    # Your current skills
    user_skills = [
        "python",
        "sql",
        "excel",
        "power bi"
    ]

    user_skills = set(
        normalize_skill(skill)
        for skill in user_skills
    )

    skill_counts = {}

    for _, job in jobs.iterrows():
        required_skills = extract_skills(
            job.get("tags_and_skills", "")
        )

        for skill in set(required_skills):
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

    rows = []

    for skill, count in skill_counts.items():
        if skill in user_skills:
            status = "Already Have"
        else:
            status = "Skill Gap"

        rows.append({
            "Skill": skill.title(),
            "Jobs_Requiring_Skill": count,
            "Skill_Status": status
        })

    result = pd.DataFrame(rows)

    result = result.sort_values(
        by="Jobs_Requiring_Skill",
        ascending=False
    )

    os.makedirs("outputs", exist_ok=True)

    result.to_csv(OUTPUT_PATH, index=False)

    print("\nSKILL GAP ANALYSIS")
    print("=" * 50)

    print(
        result.head(20).to_string(index=False)
    )

    print("\nSkill gap analysis completed!")
    print(f"Output saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()