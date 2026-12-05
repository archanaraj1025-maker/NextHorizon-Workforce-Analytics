
import pandas as pd
import os

SKILL_GAP_PATH = "outputs/skill_gap.csv"
OUTPUT_PATH = "outputs/career_roadmap.csv"

# Learning roadmap for Data Analyst roles
skill_learning_map = {
    "Advanced Excel": {
        "priority": 1,
        "duration": "1 week",
        "topics": "Pivot Tables, XLOOKUP, dashboards"
    },
    "Power Query": {
        "priority": 2,
        "duration": "1 week",
        "topics": "Data cleaning, transformation, ETL"
    },
    "Tableau": {
        "priority": 3,
        "duration": "2 weeks",
        "topics": "Charts, calculated fields, dashboards"
    },
    "MySQL": {
        "priority": 4,
        "duration": "2 weeks",
        "topics": "Joins, subqueries, window functions"
    },
    "Business Analysis": {
        "priority": 5,
        "duration": "1 week",
        "topics": "Business KPIs, requirements, insights"
    },
    "Business Intelligence": {
        "priority": 6,
        "duration": "1 week",
        "topics": "Data modeling, reporting, KPIs"
    }
}


def main():
    print("Loading skill gap analysis...")

    skills = pd.read_csv(SKILL_GAP_PATH)

    skill_gaps = skills[
        skills["Skill_Status"] == "Skill Gap"
    ]

    roadmap = []

    for _, row in skill_gaps.iterrows():
        skill = row["Skill"]

        if skill in skill_learning_map:
            details = skill_learning_map[skill]

            roadmap.append({
                "Skill": skill,
                "Priority": details["priority"],
                "Duration": details["duration"],
                "Learning_Topics": details["topics"],
                "Jobs_Requiring_Skill":
                    row["Jobs_Requiring_Skill"]
            })

    roadmap_df = pd.DataFrame(roadmap)

    if not roadmap_df.empty:
        roadmap_df = roadmap_df.sort_values(
            by="Priority"
        )

    os.makedirs("outputs", exist_ok=True)

    roadmap_df.to_csv(OUTPUT_PATH, index=False)

    print("\nPERSONALIZED CAREER ROADMAP")
    print("=" * 60)

    if roadmap_df.empty:
        print("No matching skills found in the roadmap.")
    else:
        print(roadmap_df.to_string(index=False))

    print("\nCareer roadmap generated successfully!")
    print(f"Output saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
