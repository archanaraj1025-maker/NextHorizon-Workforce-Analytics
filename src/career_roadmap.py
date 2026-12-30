import pandas as pd
import os
import json

SKILL_GAP_PATH = "outputs/skill_gap.csv"
OUTPUT_PATH = "outputs/career_roadmap.csv"
PROFILE_PATH = "config/user_profile.json"

LEARNING_CONTENT = {
    "advanced excel": ("1 week", "Pivot Tables, XLOOKUP, dashboards"),
    "power query": ("1 week", "Data cleaning, transformation, ETL"),
    "tableau": ("2 weeks", "Charts, calculated fields, dashboards"),
    "mysql": ("2 weeks", "Joins, subqueries, window functions"),
    "business analysis": ("1 week", "Business KPIs, requirements, insights"),
    "business intelligence": ("1 week", "Data modeling, reporting, KPIs"),
    "data visualization": ("1 week", "Charts, storytelling, dashboard design"),
    "dax": ("1 week", "Measures, calculated columns, filter context"),
    "statistics": ("2 weeks", "Probability, hypothesis testing, distributions"),
    "python": ("2 weeks", "Python, Pandas, data processing"),
    "sql": ("2 weeks", "Queries, joins, grouping, window functions"),
    "machine learning": ("3 weeks", "Regression, classification, model evaluation"),
    "artificial intelligence": ("2 weeks", "AI fundamentals, applications, algorithms"),
    "deep learning": ("3 weeks", "Neural networks, CNN, model training"),
    "nlp": ("2 weeks", "Text processing, tokenization, NLP models"),
    "java": ("2 weeks", "OOP, collections, exception handling"),
    "c": ("2 weeks", "C programming, pointers, memory management"),
    "c++": ("3 weeks", "OOP, STL, memory management"),
    "linux": ("1 week", "Linux commands, shell scripting, file management"),
    "spark": ("2 weeks", "PySpark, transformations, distributed processing"),
    "airflow": ("1 week", "DAGs, operators, scheduling, pipelines"),
    "aws": ("2 weeks", "S3, IAM, Athena, cloud fundamentals"),
    "etl": ("1 week", "Extract, transform, load, data pipelines"),
    "azure": ("2 weeks", "Azure Data Factory, storage, cloud services"),
    "docker": ("1 week", "Containers, images, Docker Compose"),
    "iot": ("2 weeks", "IoT architecture, device communication, applications"),
    "arduino": ("1 week", "Arduino programming, GPIO, sensor interfacing"),
    "esp32": ("1 week", "ESP32 programming, Wi-Fi, Bluetooth"),
    "mqtt": ("1 week", "MQTT protocol, broker, publish-subscribe"),
    "sensors": ("1 week", "Sensor interfacing, calibration, data acquisition"),
    "embedded c": ("2 weeks", "Embedded C, registers, interrupts"),
    "microcontrollers": ("2 weeks", "Microcontroller architecture, GPIO, timers"),
    "rtos": ("2 weeks", "Tasks, scheduling, synchronization"),
    "firmware": ("2 weeks", "Firmware development, debugging, testing"),
    "communication protocols": ("1 week", "UART, SPI, I2C, CAN"),
    "verilog": ("2 weeks", "Verilog HDL, modules, testbenches"),
    "vhdl": ("2 weeks", "VHDL syntax, design units, simulation"),
    "rtl design": ("2 weeks", "RTL coding, synthesis, verification"),
    "digital electronics": ("2 weeks", "Logic gates, combinational and sequential circuits"),
    "cmos": ("2 weeks", "CMOS technology, fabrication, logic design"),
    "fpga": ("2 weeks", "FPGA architecture, implementation, testing"),
    "asic": ("2 weeks", "ASIC design flow, synthesis, physical design"),
    "physical design": ("3 weeks", "Floorplanning, placement, routing, timing")
}

ROLE_SKILLS = {
    "data analyst": [
        "advanced excel", "sql", "power query", "tableau", "mysql",
        "business analysis", "business intelligence", "data visualization",
        "dax", "python"
    ],
    "data scientist": [
        "python", "sql", "statistics", "machine learning",
        "artificial intelligence", "deep learning", "nlp"
    ],
    "data engineer": [
        "python", "sql", "linux", "spark", "airflow", "aws", "etl", "mysql"
    ],
    "business analyst": [
        "advanced excel", "sql", "business analysis",
        "business intelligence", "power query", "tableau", "data visualization"
    ],
    "machine learning engineer": [
        "python", "machine learning", "deep learning",
        "sql", "statistics", "docker", "aws"
    ],
    "ai engineer": [
        "python", "artificial intelligence", "machine learning",
        "deep learning", "nlp", "sql"
    ],
    "python developer": ["python", "sql", "linux", "docker", "aws"],
    "sql developer": ["sql", "mysql", "python", "etl"],
    "power bi developer": [
        "sql", "dax", "power query", "data visualization",
        "business intelligence", "advanced excel"
    ],
    "bi analyst": [
        "sql", "business intelligence", "dax",
        "tableau", "power query", "data visualization"
    ],
    "software developer": ["python", "java", "c++", "sql", "linux", "docker"],
    "cloud data engineer": [
        "python", "sql", "aws", "azure", "spark",
        "airflow", "etl", "linux", "docker"
    ],
    "iot engineer": [
        "c", "c++", "iot", "arduino", "esp32",
        "mqtt", "sensors", "communication protocols"
    ],
    "embedded systems engineer": [
        "c", "c++", "embedded c", "microcontrollers",
        "rtos", "firmware", "communication protocols"
    ],
    "vlsi design engineer": [
        "verilog", "vhdl", "rtl design", "digital electronics",
        "cmos", "fpga", "asic", "physical design"
    ]
}


def normalize_skill(skill):
    return str(skill).strip().lower()


def get_role_skills(preferred_role):
    role = normalize_skill(preferred_role)
    return ROLE_SKILLS.get(role, ROLE_SKILLS["data analyst"])


def generate_career_roadmap(skill_gaps, preferred_role):
    role_skills = get_role_skills(preferred_role)

    missing_skills = skill_gaps[
        skill_gaps["Skill_Status"] == "Skill Gap"
    ]

    roadmap = []

    for skill in role_skills:
        matching_rows = missing_skills[
            missing_skills["Skill"].apply(normalize_skill) == skill
        ]

        if matching_rows.empty:
            continue

        duration, topics = LEARNING_CONTENT[skill]

        roadmap.append({
            "Skill": skill.title(),
            "Priority": len(roadmap) + 1,
            "Duration": duration,
            "Learning_Topics": topics,
            "Jobs_Requiring_Skill": int(
                matching_rows.iloc[0]["Jobs_Requiring_Skill"]
            ),
            "Preferred_Role": preferred_role
        })

    return pd.DataFrame(roadmap)


def main():
    print("=" * 55)
    print("PERSONALIZED CAREER ROADMAP")
    print("=" * 55)


import pandas as pd
import os
import json

SKILL_GAP_PATH = "outputs/skill_gap.csv"
OUTPUT_PATH = "outputs/career_roadmap.csv"
PROFILE_PATH = "config/user_profile.json"


# -----------------------------------------
# SKILL ALIASES
# -----------------------------------------

SKILL_ALIASES = {
    "powerbi": "power bi",
    "power-bi": "power bi",
    "ms power bi": "power bi",
    "microsoft power bi": "power bi",
    "ms excel": "excel",
    "microsoft excel": "excel",
    "machine-learning": "machine learning",
    "ml": "machine learning",
    "structured query language": "sql",
    "python programming": "python",
    "mysql database": "mysql",
    "ms sql": "sql",
    "dax language": "dax"
}


def normalize_skill(skill):
    value = str(skill).strip().lower()
    return SKILL_ALIASES.get(value, value)


# -----------------------------------------
# LEARNING CONTENT
# -----------------------------------------

LEARNING_CONTENT = {
    "advanced excel": ("1 week", "Pivot Tables, XLOOKUP, dashboards"),
    "excel": ("1 week", "Formulas, Pivot Tables, XLOOKUP, dashboards"),
    "power bi": ("2 weeks", "Power BI Desktop, data modeling, DAX, dashboards"),
    "power query": ("1 week", "Data cleaning, transformation, ETL"),
    "tableau": ("2 weeks", "Charts, calculated fields, dashboards"),
    "mysql": ("2 weeks", "Joins, subqueries, window functions"),
    "business analysis": ("1 week", "Business KPIs, requirements, insights"),
    "business intelligence": ("1 week", "Data modeling, reporting, KPIs"),
    "data visualization": ("1 week", "Charts, storytelling, dashboard design"),
    "dax": ("1 week", "Measures, calculated columns, filter context"),
    "statistics": ("2 weeks", "Probability, hypothesis testing, distributions"),
    "python": ("2 weeks", "Python, Pandas, data processing"),
    "sql": ("2 weeks", "Queries, joins, grouping, window functions"),
    "machine learning": ("3 weeks", "Regression, classification, model evaluation"),
    "artificial intelligence": ("2 weeks", "AI fundamentals, applications, algorithms"),
    "deep learning": ("3 weeks", "Neural networks, CNN, model training"),
    "nlp": ("2 weeks", "Text processing, tokenization, NLP models"),
    "java": ("2 weeks", "OOP, collections, exception handling"),
    "c": ("2 weeks", "C programming, pointers, memory management"),
    "c++": ("3 weeks", "OOP, STL, memory management"),
    "linux": ("1 week", "Linux commands, shell scripting, file management"),
    "spark": ("2 weeks", "PySpark, transformations, distributed processing"),
    "airflow": ("1 week", "DAGs, operators, scheduling, pipelines"),
    "aws": ("2 weeks", "S3, IAM, Athena, cloud fundamentals"),
    "etl": ("1 week", "Extract, transform, load, data pipelines"),
    "azure": ("2 weeks", "Azure Data Factory, storage, cloud services"),
    "docker": ("1 week", "Containers, images, Docker Compose"),
    "iot": ("2 weeks", "IoT architecture, device communication, applications"),
    "arduino": ("1 week", "Arduino programming, GPIO, sensor interfacing"),
    "esp32": ("1 week", "ESP32 programming, Wi-Fi, Bluetooth"),
    "mqtt": ("1 week", "MQTT protocol, broker, publish-subscribe"),
    "sensors": ("1 week", "Sensor interfacing, calibration, data acquisition"),
    "embedded c": ("2 weeks", "Embedded C, registers, interrupts"),
    "microcontrollers": ("2 weeks", "Microcontroller architecture, GPIO, timers"),
    "rtos": ("2 weeks", "Tasks, scheduling, synchronization"),
    "firmware": ("2 weeks", "Firmware development, debugging, testing"),
    "communication protocols": ("1 week", "UART, SPI, I2C, CAN"),
    "verilog": ("2 weeks", "Verilog HDL, modules, testbenches"),
    "vhdl": ("2 weeks", "VHDL syntax, design units, simulation"),
    "rtl design": ("2 weeks", "RTL coding, synthesis, verification"),
    "digital electronics": ("2 weeks", "Logic gates, combinational and sequential circuits"),
    "cmos": ("2 weeks", "CMOS technology, fabrication, logic design"),
    "fpga": ("2 weeks", "FPGA architecture, implementation, testing"),
    "asic": ("2 weeks", "ASIC design flow, synthesis, physical design"),
    "physical design": ("3 weeks", "Floorplanning, placement, routing, timing")
}


# -----------------------------------------
# ROLE-SPECIFIC SKILLS
# -----------------------------------------

ROLE_SKILLS = {
    "data analyst": [
        "advanced excel",
        "excel",
        "sql",
        "python",
        "power bi",
        "power query",
        "tableau",
        "mysql",
        "business analysis",
        "business intelligence",
        "data visualization",
        "dax"
    ],

    "data scientist": [
        "python", "sql", "statistics", "machine learning",
        "artificial intelligence", "deep learning", "nlp"
    ],

    "data engineer": [
        "python", "sql", "linux", "spark", "airflow",
        "aws", "etl", "mysql"
    ],

    "business analyst": [
        "advanced excel", "excel", "sql", "business analysis",
        "business intelligence", "power query", "tableau",
        "data visualization"
    ],

    "machine learning engineer": [
        "python", "machine learning", "deep learning",
        "sql", "statistics", "docker", "aws"
    ],

    "ai engineer": [
        "python", "artificial intelligence", "machine learning",
        "deep learning", "nlp", "sql"
    ],

    "python developer": [
        "python", "sql", "linux", "docker", "aws"
    ],

    "sql developer": [
        "sql", "mysql", "python", "etl"
    ],

    "power bi developer": [
        "sql", "dax", "power bi", "power query",
        "data visualization", "business intelligence",
        "advanced excel"
    ],

    "bi analyst": [
        "sql", "business intelligence", "dax",
        "tableau", "power query", "data visualization",
        "power bi"
    ],

    "software developer": [
        "python", "java", "c++", "sql", "linux", "docker"
    ],

    "cloud data engineer": [
        "python", "sql", "aws", "azure", "spark",
        "airflow", "etl", "linux", "docker"
    ],

    "iot engineer": [
        "c", "c++", "iot", "arduino", "esp32",
        "mqtt", "sensors", "communication protocols"
    ],

    "embedded systems engineer": [
        "c", "c++", "embedded c", "microcontrollers",
        "rtos", "firmware", "communication protocols"
    ],

    "vlsi design engineer": [
        "verilog", "vhdl", "rtl design", "digital electronics",
        "cmos", "fpga", "asic", "physical design"
    ]
}


# -----------------------------------------
# ROLE SKILL LOOKUP
# -----------------------------------------

def get_role_skills(preferred_role):

    role = str(preferred_role).strip().lower()

    return ROLE_SKILLS.get(
        role,
        ROLE_SKILLS["data analyst"]
    )


# -----------------------------------------
# CAREER ROADMAP GENERATOR
# -----------------------------------------

def generate_career_roadmap(skill_gaps, preferred_role):

    role_skills = get_role_skills(preferred_role)

    missing_skills = skill_gaps[
        skill_gaps["Skill_Status"] == "Skill Gap"
    ].copy()

    if missing_skills.empty:
        return pd.DataFrame()

    missing_skills["Normalized_Skill"] = (
        missing_skills["Skill"].apply(normalize_skill)
    )

    roadmap = []

    for skill in role_skills:

        matching_rows = missing_skills[
            missing_skills["Normalized_Skill"] == skill
        ]

        if matching_rows.empty:
            continue

        content = LEARNING_CONTENT.get(skill)

        if content is None:
            continue

        duration, topics = content

        roadmap.append({
            "Skill": skill.title(),
            "Priority": len(roadmap) + 1,
            "Duration": duration,
            "Learning_Topics": topics,
            "Jobs_Requiring_Skill": int(
                matching_rows.iloc[0]["Jobs_Requiring_Skill"]
            ),
            "Preferred_Role": preferred_role
        })

    return pd.DataFrame(roadmap)


# -----------------------------------------
# MAIN - CSV ROADMAP GENERATION
# -----------------------------------------

def main():

    print("=" * 55)
    print("PERSONALIZED CAREER ROADMAP")
    print("=" * 55)

    with open(
        PROFILE_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    preferred_role = profile.get(
        "preferred_role",
        "Data Analyst"
    )

    skill_gaps = pd.read_csv(SKILL_GAP_PATH)

    roadmap_df = generate_career_roadmap(
        skill_gaps,
        preferred_role
    )

    os.makedirs("outputs", exist_ok=True)

    roadmap_df.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nPREFERRED ROLE:", preferred_role)

    print("\nLEARNING ROADMAP")
    print("=" * 55)

    if roadmap_df.empty:
        print("No matching skill gaps found for this role.")

    else:
        print(roadmap_df.to_string(index=False))

    print("\nCareer roadmap generated successfully!")
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
