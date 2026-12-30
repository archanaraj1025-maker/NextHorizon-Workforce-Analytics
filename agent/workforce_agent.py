
from pathlib import Path
import re
from functools import lru_cache

import pandas as pd


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "jobs_cleaned.csv"


# =====================================================
# DATASET LOADING
# =====================================================

@lru_cache(maxsize=1)
def load_jobs():
    """Load and validate the cleaned job-market dataset."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH, low_memory=False)

    required = [
        "title",
        "company_name",
        "location",
        "tags_and_skills",
    ]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Required column missing: {col}")

    return df


# =====================================================
# JOB MARKET ANALYTICS
# =====================================================

def split_skills(value):
    if pd.isna(value):
        return []

    skills = re.split(r"[,;|]", str(value))

    return [
        skill.strip().lower()
        for skill in skills
        if skill.strip()
    ]


def top_skills(limit=10):
    df = load_jobs()
    counts = {}

    for value in df["tags_and_skills"].dropna():
        for skill in set(split_skills(value)):
            counts[skill] = counts.get(skill, 0) + 1

    result = sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:limit]

    return [
        {"skill": skill, "job_count": int(count)}
        for skill, count in result
    ]


def top_locations(limit=10):
    df = load_jobs()

    values = (
        df["location"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]
    counts = values.value_counts().head(limit)

    return [
        {"location": str(name), "job_count": int(count)}
        for name, count in counts.items()
    ]


def top_roles(limit=10):
    df = load_jobs()

    values = (
        df["title"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]
    counts = values.value_counts().head(limit)

    return [
        {"job_title": str(name), "job_count": int(count)}
        for name, count in counts.items()
    ]


def salary_insights(limit=10):
    df = load_jobs().copy()

    required = [
        "minimum_salary",
        "maximum_salary",
        "currency",
        "title",
    ]

    missing = [col for col in required if col not in df.columns]

    if missing:
        return {
            "message": "Salary columns unavailable.",
            "missing_columns": missing,
        }

    df["minimum_salary"] = pd.to_numeric(
        df["minimum_salary"], errors="coerce"
    )

    df["maximum_salary"] = pd.to_numeric(
        df["maximum_salary"], errors="coerce"
    )

    salary_data = df.dropna(
        subset=["minimum_salary", "maximum_salary"]
    ).copy()

    salary_data = salary_data[
        (salary_data["minimum_salary"] >= 0)
        & (salary_data["maximum_salary"] >= salary_data["minimum_salary"])
    ]

    if salary_data.empty:
        return {
            "salary_records": 0,
            "currency_summary": [],
            "message": "No valid salary records found.",
        }

    salary_data["currency"] = (
        salary_data["currency"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    salary_data.loc[
        salary_data["currency"] == "",
        "currency",
    ] = "Unknown"

    summary = (
        salary_data.groupby("currency")
        .agg(
            jobs=("title", "count"),
            average_minimum=("minimum_salary", "mean"),
            average_maximum=("maximum_salary", "mean"),
            median_minimum=("minimum_salary", "median"),
            median_maximum=("maximum_salary", "median"),
        )
        .reset_index()
        .sort_values("jobs", ascending=False)
        .head(limit)
        .round(2)
    )

    return {
        "salary_records": int(len(salary_data)),
        "currency_summary": summary.to_dict(orient="records"),
    }


def extract_limit(question, default=10):
    match = re.search(
        r"\b(?:top|first|show)\s+(\d+)\b",
        question,
    )

    if match:
        return max(1, min(int(match.group(1)), 50))

    return default


# =====================================================
# YEAR-WISE ROADMAPS
# =====================================================

YEAR_ROADMAP = {
    "1st year": {
        "focus": (
            "Build strong fundamentals, explore engineering "
            "domains and develop consistent study habits."
        ),
        "learn": [
            "Choose one primary language: C/C++ or Python.",
            "Learn variables, data types, conditions, loops and functions.",
            "Understand basic engineering and computer fundamentals.",
            "Study matrices, vectors, calculus and probability basics.",
            "Learn basic SQL if interested in software careers.",
            "Learn Git and GitHub fundamentals.",
        ],
        "projects": [
            "Student marks and grade calculator.",
            "Unit converter or calculator.",
            "Personal portfolio webpage.",
            "Simple expense tracker using Python.",
        ],
        "milestones": [
            "Write small programs regularly.",
            "Publish two beginner projects on GitHub.",
            "Create a basic learning portfolio.",
            "Explore different engineering career paths.",
        ],
    },

    "2nd year": {
        "focus": (
            "Strengthen programming, core subjects, "
            "technical tools and problem-solving skills."
        ),
        "learn": [
            "Learn OOP concepts: classes, objects, inheritance and polymorphism.",
            "Study arrays, strings, searching and sorting.",
            "Learn linked lists, stacks, queues and recursion.",
            "Study DBMS, SQL joins, keys and normalization.",
            "Practise one additional programming language.",
            "Learn Git branches and collaborative development.",
        ],
        "projects": [
            "Library or inventory management system.",
            "Student/course database using SQL.",
            "Campus event or complaint portal.",
            "Python data analysis project.",
        ],
        "milestones": [
            "Solve beginner and intermediate coding problems.",
            "Complete two documented projects.",
            "Participate in a hackathon or technical event.",
            "Prepare a basic resume.",
            "Explore summer internships.",
        ],
    },

    "3rd year": {
        "focus": (
            "Choose a specialization and develop "
            "internship-ready technical skills."
        ),
        "learn": [
            "Deepen your knowledge of branch-specific subjects.",
            "Learn advanced tools used in your engineering domain.",
            "Build practical projects related to your specialization.",
            "Practise aptitude and technical communication.",
            "Explore internship and research opportunities.",
            "Prepare for technical interviews.",
        ],
        "projects": [
            "Branch-specific practical project.",
            "Simulation or design-based project.",
            "Industry-oriented technical application.",
            "Major project with proper documentation.",
        ],
        "milestones": [
            "Build a focused project portfolio.",
            "Apply for internships.",
            "Practise technical interviews.",
            "Improve resume and project explanations.",
        ],
    },

    "4th year": {
        "focus": (
            "Convert technical knowledge and projects "
            "into placement, higher-study or career opportunities."
        ),
        "learn": [
            "Revise important branch-specific subjects.",
            "Deepen knowledge of your chosen specialization.",
            "Prepare aptitude and technical interviews.",
            "Understand target company job descriptions.",
            "Improve project demonstrations and documentation.",
            "Practise HR and behavioural interview questions.",
        ],
        "projects": [
            "Complete and demonstrate your final-year project.",
            "Improve an existing project with testing.",
            "Prepare a technical project case study.",
        ],
        "milestones": [
            "Maintain a tailored one-page resume.",
            "Keep GitHub and LinkedIn updated.",
            "Practise mock interviews.",
            "Apply consistently and track applications.",
        ],
    },
}


# =====================================================
# BRANCH GUIDES
# =====================================================

BRANCH_GUIDES = {

    "CSE / IT": {
        "patterns": [
            r"\bcse\b",
            r"\bcomputer science\b",
            r"\bcomputer engineering\b",
            r"\binformation technology\b",
            r"\bit branch\b",
            r"\bit engineering\b",
        ],
        "focus": (
            "Build strong software development and computer "
            "science fundamentals."
        ),
        "learn": [
            "Programming fundamentals using C, C++ or Python.",
            "Object-oriented programming.",
            "Data Structures and Algorithms.",
            "DBMS and SQL.",
            "Operating Systems.",
            "Computer Networks.",
            "Web development and APIs.",
            "Git, GitHub and software engineering.",
        ],
        "projects": [
            "Student management system using Python and SQL.",
            "Personal portfolio website.",
            "Library management web application.",
            "Job recommendation application.",
            "Online examination system.",
        ],
        "tools": [
            "Python, C++ or Java.",
            "VS Code.",
            "Git and GitHub.",
            "MySQL or PostgreSQL.",
            "HTML, CSS and JavaScript.",
        ],
    },

    "ECE": {
        "patterns": [
            r"\bece\b",
            r"\belectronics and communication\b",
            r"\belectronics & communication\b",
            r"\belectronics communication engineering\b",
        ],
        "focus": (
            "Build electronics fundamentals and explore "
            "embedded systems, communication, IoT and VLSI."
        ),
        "learn": [
            "Network Theory and circuit analysis.",
            "Analog Electronics and Digital Electronics.",
            "Signals and Systems.",
            "Electronic Devices and Circuits.",
            "C programming and Embedded C.",
            "Microprocessors and Microcontrollers.",
            "Communication Systems.",
            "VLSI and semiconductor fundamentals.",
            "IoT and sensor interfacing.",
        ],
        "projects": [
            "Arduino-based temperature monitoring system.",
            "Automatic street light using an LDR sensor.",
            "Smart energy meter prototype.",
            "IoT-based environmental monitoring system.",
            "Microcontroller-based home automation.",
            "Digital electronics-based counter or logic circuit.",
        ],
        "tools": [
            "C and Embedded C.",
            "Arduino IDE.",
            "MATLAB basics.",
            "Proteus circuit simulation.",
            "LTspice.",
            "Basic PCB design tools.",
        ],
    },

    "Electrical": {
        "patterns": [
            r"\beee\b",
            r"\belectrical engineering\b",
            r"\belectrical branch\b",
            r"\belectrical and electronics\b",
        ],
        "focus": (
            "Develop electrical engineering fundamentals "
            "and practical knowledge of power and control systems."
        ),
        "learn": [
            "Basic Electrical and Network Theory.",
            "Electrical Machines and Transformers.",
            "Power Systems and Power Generation.",
            "Power Electronics and Drives.",
            "Control Systems.",
            "Electrical Measurements and Instrumentation.",
            "Renewable Energy.",
            "Smart Grid fundamentals.",
        ],
        "projects": [
            "Smart energy monitoring system.",
            "Solar power monitoring prototype.",
            "Automatic power factor correction demonstration.",
            "Electrical load monitoring using sensors.",
            "Basic motor control project.",
        ],
        "tools": [
            "MATLAB and Simulink.",
            "ETAP fundamentals.",
            "C programming.",
            "Electrical circuit simulation tools.",
        ],
    },

    "Mechanical": {
        "patterns": [
            r"\bmechanical\b",
            r"\bmechanical engineering\b",
            r"\bmech branch\b",
        ],
        "focus": (
            "Build mechanical design, manufacturing, "
            "thermal engineering and automation fundamentals."
        ),
        "learn": [
            "Engineering Mechanics and Strength of Materials.",
            "Thermodynamics and Heat Transfer.",
            "Fluid Mechanics.",
            "Theory of Machines and Machine Design.",
            "Manufacturing Processes.",
            "Material Science.",
            "CAD and basic automation concepts.",
            "Robotics fundamentals.",
        ],
        "projects": [
            "3D CAD model of a mechanical component.",
            "Mini robotic arm prototype.",
            "Solar-powered mechanical system.",
            "Design and analysis of a machine component.",
            "Simple automation mechanism.",
        ],
        "tools": [
            "AutoCAD.",
            "SolidWorks or Fusion 360.",
            "ANSYS fundamentals.",
            "MATLAB basics.",
        ],
    },

    "Civil": {
        "patterns": [
            r"\bcivil\b",
            r"\bcivil engineering\b",
            r"\bcivil branch\b",
        ],
        "focus": (
            "Develop structural, construction, surveying "
            "and infrastructure engineering skills."
        ),
        "learn": [
            "Engineering Mechanics.",
            "Strength of Materials.",
            "Structural Analysis.",
            "Building Materials and Construction.",
            "Surveying and Geomatics.",
            "Geotechnical Engineering.",
            "Transportation Engineering.",
            "Environmental Engineering.",
            "Estimation and Costing.",
        ],
        "projects": [
            "Small residential building design.",
            "Quantity estimation for a building.",
            "Surveying and land measurement exercise.",
            "Rainwater harvesting system design.",
            "Basic structural analysis project.",
        ],
        "tools": [
            "AutoCAD.",
            "STAAD.Pro fundamentals.",
            "Revit or equivalent BIM tools.",
            "Excel for estimation and costing.",
        ],
    },

    "AI / Data Science": {
        "patterns": [
            r"\bai and data science\b",
            r"\bartificial intelligence and data science\b",
            r"\bai branch\b",
            r"\bai engineering\b",
            r"\bai engineer\b",
            r"\bdata science branch\b",
            r"\bdata science engineering\b",
            r"\bdata science student\b",
            r"\bdata analytics branch\b",
            r"\baids\b",
            r"\bartificial intelligence\b",
            r"\bdata science\b",
        ],
        "focus": (
            "Build programming, mathematics, data analytics "
            "and machine learning skills."
        ),
        "learn": [
            "Python programming and problem solving.",
            "Statistics, probability and linear algebra.",
            "SQL and database fundamentals.",
            "NumPy and Pandas.",
            "Data visualization.",
            "Data Structures and Algorithms.",
            "Machine Learning fundamentals.",
            "Model evaluation and feature engineering.",
            "Deep Learning and responsible AI.",
        ],
        "projects": [
            "Exploratory data analysis of a real dataset.",
            "Student performance prediction project.",
            "Customer segmentation using clustering.",
            "Machine learning prediction application.",
            "Interactive data analytics dashboard.",
        ],
        "tools": [
            "Python.",
            "SQL.",
            "Pandas and NumPy.",
            "Matplotlib or Plotly.",
            "Scikit-learn.",
            "Jupyter Notebook.",
            "Git and GitHub.",
        ],
    },
}


# =====================================================
# YEAR-SPECIFIC BRANCH LEARNING
# =====================================================

BRANCH_YEAR_LEARNING = {

    "CSE / IT": {
        "1st year": [
            "C/C++ or Python programming fundamentals.",
            "Basic mathematics and computer fundamentals.",
            "Problem-solving and logical thinking.",
            "HTML and CSS basics.",
        ],
        "2nd year": [
            "Object-oriented programming.",
            "Data Structures and Algorithms.",
            "DBMS and SQL.",
            "Discrete Mathematics and Computer Organization.",
        ],
        "3rd year": [
            "Operating Systems and Computer Networks.",
            "Web development and APIs.",
            "Software Engineering and testing.",
            "Advanced DSA and specialization projects.",
        ],
        "4th year": [
            "Revise DSA, DBMS, OS and Computer Networks.",
            "Prepare for software engineering interviews.",
            "Build and deploy a final-year software project.",
            "Explore backend, cloud, AI or cybersecurity roles.",
        ],
    },

    "ECE": {
        "1st year": [
            "Basic Electrical and Electronics Engineering.",
            "Engineering Mathematics and Physics.",
            "C programming fundamentals.",
            "Basic circuit concepts.",
        ],
        "2nd year": [
            "Network Theory and circuit analysis.",
            "Analog and Digital Electronics.",
            "Signals and Systems.",
            "Electronic Devices and Circuits.",
            "C programming and Embedded C.",
        ],
        "3rd year": [
            "Microprocessors and Microcontrollers.",
            "Communication Systems.",
            "Control Systems.",
            "VLSI Design fundamentals.",
            "IoT and embedded system development.",
        ],
        "4th year": [
            "Revise core electronics and communication subjects.",
            "Practise Embedded C and microcontroller programming.",
            "Explore VLSI, IoT, embedded or communication careers.",
            "Complete and demonstrate a final-year electronics project.",
        ],
    },

    "Electrical": {
        "1st year": [
            "Basic Electrical Engineering.",
            "Circuit Theory.",
            "Engineering Mathematics.",
            "Basic electrical measurements.",
        ],
        "2nd year": [
            "Electrical Machines.",
            "Network Analysis.",
            "Analog and Digital Electronics.",
            "Electromagnetic fundamentals.",
        ],
        "3rd year": [
            "Power Systems.",
            "Power Electronics.",
            "Control Systems.",
            "Electrical Drives and Instrumentation.",
        ],
        "4th year": [
            "Revise Electrical Machines and Power Systems.",
            "Explore renewable energy and smart grids.",
            "Practise MATLAB, Simulink and ETAP basics.",
            "Complete a practical electrical engineering project.",
        ],
    },

    "Mechanical": {
        "1st year": [
            "Engineering Mechanics.",
            "Engineering Graphics.",
            "Basic Mechanical Engineering.",
            "Engineering Mathematics.",
        ],
        "2nd year": [
            "Strength of Materials.",
            "Thermodynamics.",
            "Fluid Mechanics.",
            "Material Science and Manufacturing Processes.",
        ],
        "3rd year": [
            "Heat Transfer and Applied Thermodynamics.",
            "Theory of Machines.",
            "Machine Design.",
            "Manufacturing Technology.",
            "CAD and engineering simulation.",
        ],
        "4th year": [
            "Revise Machine Design and Thermal Engineering.",
            "Explore CAD, CAM, automation or robotics.",
            "Practise SolidWorks, AutoCAD or ANSYS.",
            "Complete a final-year mechanical design project.",
        ],
    },

    "Civil": {
        "1st year": [
            "Engineering Mechanics.",
            "Engineering Graphics.",
            "Basic Civil Engineering.",
            "Engineering Mathematics.",
        ],
        "2nd year": [
            "Strength of Materials.",
            "Surveying.",
            "Building Materials.",
            "Fluid Mechanics and Structural Analysis.",
        ],
        "3rd year": [
            "Geotechnical Engineering.",
            "Transportation Engineering.",
            "Environmental Engineering.",
            "Design of Concrete and Steel Structures.",
            "Estimation and Costing.",
        ],
        "4th year": [
            "Revise structural and construction fundamentals.",
            "Practise AutoCAD and STAAD.Pro.",
            "Explore BIM and project management.",
            "Complete a final-year civil engineering project.",
        ],
    },

    "AI / Data Science": {
        "1st year": [
            "Python programming fundamentals.",
            "Engineering Mathematics.",
            "Basic statistics and probability.",
            "Problem-solving and Git/GitHub.",
        ],
        "2nd year": [
            "Data Structures and Algorithms.",
            "SQL and DBMS.",
            "Linear Algebra and Statistics.",
            "NumPy, Pandas and data visualization.",
        ],
        "3rd year": [
            "Supervised and unsupervised Machine Learning.",
            "Regression, classification and clustering.",
            "Feature engineering and model evaluation.",
            "Deep Learning fundamentals.",
            "Real-world AI and Data Analytics projects.",
        ],
        "4th year": [
            "Revise Python, SQL, Statistics and Machine Learning.",
            "Practise model evaluation and feature engineering.",
            "Explore Deep Learning and Generative AI.",
            "Build and deploy an end-to-end AI project.",
            "Prepare for Data Analyst, Data Scientist or AI Engineer roles.",
        ],
    },
}


# =====================================================
# PROGRAMMING ROADMAPS
# =====================================================

PROGRAMMING_GUIDES = {
    "python": [
        "Syntax, variables and data types.",
        "Conditions, loops and functions.",
        "Lists, tuples, sets and dictionaries.",
        "Files, exceptions and modules.",
        "OOP and testing basics.",
        "Small automation or data projects.",
    ],
    "java": [
        "Syntax, variables and control flow.",
        "Methods, arrays and strings.",
        "Classes, objects and OOP.",
        "Collections and exception handling.",
        "Data structures and JDBC/SQL concepts.",
        "Build a small console or database application.",
    ],
    "c++": [
        "Syntax, variables and operators.",
        "Conditions, loops and functions.",
        "Arrays, strings and pointers/references.",
        "Classes and OOP.",
        "STL: vector, map, set, stack and queue.",
        "Practise DSA problems and build a project.",
    ],
    "sql": [
        "SELECT, WHERE, ORDER BY and LIMIT.",
        "Aggregate functions and GROUP BY.",
        "INNER JOIN, LEFT JOIN and subqueries.",
        "INSERT, UPDATE and DELETE.",
        "Keys, constraints and normalization.",
        "Practise queries on a sample database.",
    ],
    "dbms": [
        "Database concepts and relational models.",
        "Tables, primary keys and foreign keys.",
        "ER diagrams and relationships.",
        "Normalization.",
        "Transactions and ACID properties.",
        "Indexes and query basics.",
    ],
}


# =====================================================
# MATHEMATICS ROADMAPS
# =====================================================

MATH_GUIDE = {
    "linear algebra": [
        "Scalars, vectors and matrices.",
        "Matrix operations and linear equations.",
        "Vector spaces and linear transformations.",
        "Eigenvalues and eigenvectors.",
        "Applications in graphics and machine learning.",
    ],
    "calculus": [
        "Functions, limits and continuity.",
        "Differentiation and applications.",
        "Integration and applications.",
        "Partial derivatives.",
        "Gradients and optimization foundations.",
    ],
    "statistics": [
        "Mean, median, mode and variance.",
        "Probability rules and conditional probability.",
        "Common probability distributions.",
        "Sampling and confidence intervals.",
        "Hypothesis testing and regression basics.",
    ],
}


# =====================================================
# DSA ROADMAP
# =====================================================

DSA_TOPICS = [
    "Programming logic, complexity and Big-O intuition.",
    "Arrays and strings.",
    "Searching and sorting.",
    "Recursion and backtracking basics.",
    "Linked lists.",
    "Stacks and queues.",
    "Hash maps and sets.",
    "Trees and binary search trees.",
    "Graphs and traversal basics.",
    "Greedy and dynamic programming fundamentals.",
]


# =====================================================
# AI / ML ROADMAP
# =====================================================

AI_ML_SEQUENCE = [
    "Python, functions, OOP and problem solving.",
    "Linear algebra, calculus, probability and statistics.",
    "NumPy, Pandas, data cleaning and visualization.",
    "Supervised and unsupervised Machine Learning.",
    "Regression, classification and clustering.",
    "Model evaluation: accuracy, precision, recall and F1-score.",
    "Scikit-learn, Jupyter notebooks and Git.",
    "Projects using real-world datasets.",
    "Deep Learning and neural networks.",
    "Generative AI, LLM fundamentals and responsible AI.",
]


# =====================================================
# INTERNSHIP AND PLACEMENT ROADMAP
# =====================================================

INTERNSHIP_STEPS = [
    "Choose one target role or domain.",
    "Build two or three relevant projects.",
    "Create a concise resume with demonstrable skills.",
    "Publish projects with clear GitHub READMEs.",
    "Practise programming, aptitude and communication.",
    "Search official company career pages and reputable portals.",
    "Tailor applications and track application status.",
    "Verify recruiters and never pay for a job offer.",
]


# =====================================================
# RESPONSE FORMATTER
# =====================================================

def _format_guidance(title, intro, sections):
    return {
        "title": title,
        "answer": intro,
        "sections": sections,
        "note": (
            "This is a suggested learning path. Adjust it to your "
            "branch, college syllabus, interests and available study time."
        ),
    }


# =====================================================
# DETECT ENGINEERING YEAR
# =====================================================

def detect_year(question):
    q = question.lower()

    patterns = {
        "1st year": [
            r"\bfirst year\b",
            r"\b1st year\b",
            r"\byear 1\b",
            r"\bfirst-year\b",
            r"\b1st-year\b",
        ],
        "2nd year": [
            r"\bsecond year\b",
            r"\b2nd year\b",
            r"\byear 2\b",
            r"\bsecond-year\b",
            r"\b2nd-year\b",
        ],
        "3rd year": [
            r"\bthird year\b",
            r"\b3rd year\b",
            r"\byear 3\b",
            r"\bthird-year\b",
            r"\b3rd-year\b",
        ],
        "4th year": [
            r"\bfourth year\b",
            r"\b4th year\b",
            r"\bfinal year\b",
            r"\byear 4\b",
            r"\bfourth-year\b",
            r"\b4th-year\b",
        ],
    }

    for year, expressions in patterns.items():
        if any(re.search(pattern, q) for pattern in expressions):
            return year

    return None


# =====================================================
# DETECT ENGINEERING BRANCH
# =====================================================

def detect_branch(question):
    q = re.sub(r"\s+", " ", question.lower()).strip()

    for branch, details in BRANCH_GUIDES.items():
        for pattern in details["patterns"]:
            if re.search(pattern, q):
                return branch

    return None


# =====================================================
# ENGINEERING STUDENT GUIDANCE
# =====================================================

def student_guidance(question):

    q = re.sub(
        r"\s+",
        " ",
        str(question).lower(),
    ).strip()

    detected_year = detect_year(q)
    detected_branch = detect_branch(q)

    # ------------------------------------------
    # BRANCH + YEAR
    # ------------------------------------------

    if detected_year and detected_branch:

        roadmap = YEAR_ROADMAP[detected_year]
        branch = BRANCH_GUIDES[detected_branch]

        branch_learning = BRANCH_YEAR_LEARNING[detected_branch][detected_year]

        sections = [
            {
                "heading": f"{detected_branch} subjects and skills for {detected_year}",
                "items": branch_learning,
            },
            {
                "heading": "General learning and career preparation",
                "items": roadmap["learn"],
            },
            {
                "heading": "Branch-specific project ideas",
                "items": branch["projects"],
            },
            {
                "heading": "Recommended tools",
                "items": branch["tools"],
            },
            {
                "heading": "Important milestones",
                "items": roadmap["milestones"],
            },
        ]

        return _format_guidance(
            f"{detected_branch} Engineering {detected_year} Roadmap",
            f"{roadmap['focus']} {branch['focus']}",
            sections,
        )

    # ------------------------------------------
    # YEAR ONLY
    # ------------------------------------------

    if detected_year:

        roadmap = YEAR_ROADMAP[detected_year]

        return _format_guidance(
            f"Engineering {detected_year} Roadmap",
            roadmap["focus"],
            [
                {
                    "heading": "What to learn",
                    "items": roadmap["learn"],
                },
                {
                    "heading": "Mini-project ideas",
                    "items": roadmap["projects"],
                },
                {
                    "heading": "Milestones",
                    "items": roadmap["milestones"],
                },
            ],
        )

    # ------------------------------------------
    # BRANCH ONLY
    # ------------------------------------------

    if detected_branch:

        branch = BRANCH_GUIDES[detected_branch]

        return _format_guidance(
            f"{detected_branch} Engineering Career Roadmap",
            branch["focus"],
            [
                {
                    "heading": "Recommended subjects and skills",
                    "items": branch["learn"],
                },
                {
                    "heading": "Mini-project ideas",
                    "items": branch["projects"],
                },
                {
                    "heading": "Recommended software and tools",
                    "items": branch["tools"],
                },
                {
                    "heading": "Career preparation",
                    "items": INTERNSHIP_STEPS,
                },
            ],
        )

    # ------------------------------------------
    # PROGRAMMING
    # ------------------------------------------

    for subject, steps in PROGRAMMING_GUIDES.items():

        if re.search(rf"\b{re.escape(subject)}\b", q):

            return _format_guidance(
                f"{subject.upper()} Learning Roadmap",
                f"Learn {subject.upper()} step by step. Practise concepts with code.",
                [
                    {
                        "heading": "Recommended sequence",
                        "items": steps,
                    }
                ],
            )

    # ------------------------------------------
    # MATHEMATICS
    # ------------------------------------------

    for subject, steps in MATH_GUIDE.items():

        if subject in q or (
            subject == "statistics" and "probability" in q
        ):

            return _format_guidance(
                f"{subject.title()} for Engineering Students",
                "Build concepts gradually and practise numerical problems.",
                [
                    {
                        "heading": "Topics to cover",
                        "items": steps,
                    }
                ],
            )

    # ------------------------------------------
    # DSA
    # ------------------------------------------

    if any(term in q for term in [
        "dsa",
        "data structure",
        "algorithm",
        "problem solving",
        "problem-solving",
        "coding practice",
    ]):

        return _format_guidance(
            "DSA and Problem-Solving Roadmap",
            "Start with logic and simple problems, then progress to algorithms.",
            [
                {
                    "heading": "Recommended sequence",
                    "items": DSA_TOPICS,
                },
                {
                    "heading": "Practice routine",
                    "items": [
                        "Understand one concept.",
                        "Solve two or three easy problems.",
                        "Trace the solution by hand.",
                        "Review time and space complexity.",
                        "Revisit mistakes after a few days.",
                    ],
                },
            ],
        )

    # ------------------------------------------
    # GIT / GITHUB
    # ------------------------------------------

    if any(term in q for term in [
        "git",
        "github",
        "version control",
    ]):

        return _format_guidance(
            "Git and GitHub Beginner Roadmap",
            "Learn version control and publish your projects professionally.",
            [
                {
                    "heading": "Learn these steps",
                    "items": [
                        "Install Git and configure username and email.",
                        "Understand repositories and staging.",
                        "Practise git init, status, add, commit and push.",
                        "Create a GitHub repository.",
                        "Write a useful README.",
                        "Learn branches, merge and pull requests.",
                        "Never upload passwords or API keys.",
                    ],
                }
            ],
        )

    # ------------------------------------------
    # PROJECT IDEAS
    # ------------------------------------------

    if any(term in q for term in [
        "mini project",
        "mini-project",
        "project idea",
        "project ideas",
        "projects for",
        "beginner project",
    ]):

        sections = [
            {
                "heading": branch,
                "items": details["projects"],
            }
            for branch, details in BRANCH_GUIDES.items()
        ]

        return _format_guidance(
            "Engineering Branch-wise Project Ideas",
            "Choose projects according to your branch and skill level.",
            sections,
        )

    # ------------------------------------------
    # AI / ML
    # ------------------------------------------

    if any(term in q for term in [
        "ai/ml",
        "ai ml",
        "aiml",
        "artificial intelligence",
        "machine learning",
        "deep learning",
        "generative ai",
    ]):

        return _format_guidance(
            "AI and Machine Learning Learning Sequence",
            "Build programming, mathematics and data-handling foundations.",
            [
                {
                    "heading": "Recommended sequence",
                    "items": AI_ML_SEQUENCE,
                }
            ],
        )

    # ------------------------------------------
    # INTERNSHIP / PLACEMENT
    # ------------------------------------------

    if any(term in q for term in [
        "internship",
        "intern",
        "placement",
        "job preparation",
        "career preparation",
    ]):

        return _format_guidance(
            "Internship and Placement Preparation",
            "Focus on demonstrable skills and genuine projects.",
            [
                {
                    "heading": "Preparation checklist",
                    "items": INTERNSHIP_STEPS,
                }
            ],
        )

    # ------------------------------------------
    # GENERAL ENGINEERING
    # ------------------------------------------

    if any(term in q for term in [
        "engineering",
        "student",
        "roadmap",
        "what should i learn",
        "basic need",
        "basics",
        "beginner",
    ]):

        return _format_guidance(
            "Engineering Student Foundation Roadmap",
            "Build strong fundamentals and practise consistently.",
            [
                {
                    "heading": "Programming and computing",
                    "items": [
                        "Start with C/C++ or Python.",
                        "Learn logic, conditions, loops and functions.",
                        "Understand debugging and problem solving.",
                    ],
                },
                {
                    "heading": "Mathematics",
                    "items": [
                        "Linear Algebra: vectors and matrices.",
                        "Calculus: limits, derivatives and integration.",
                        "Statistics and probability fundamentals.",
                    ],
                },
                {
                    "heading": "Projects and exploration",
                    "items": [
                        "Build two beginner projects.",
                        "Explore projects related to your branch.",
                        "Practise Git and GitHub.",
                    ],
                },
                {
                    "heading": "Career preparation",
                    "items": INTERNSHIP_STEPS,
                },
            ],
        )

    return None


# =====================================================
# MAIN QUESTION ANSWERING ENGINE
# =====================================================

def answer_query(question):
    """
    Rule-based workforce analytics and student guidance assistant.
    """

    original_question = str(question).strip()
    q = original_question.lower()

    if not q:
        return {
            "question": original_question,
            "answer": "Please enter a question.",
        }

    # Student guidance
    guidance = student_guidance(original_question)

    if guidance is not None:
        return {
            "question": original_question,
            "type": "student_guidance",
            "data": guidance,
            "answer": guidance["answer"],
        }

    limit = extract_limit(q)

    # Top skills
    if any(word in q for word in [
        "skill",
        "technology",
        "technologies",
    ]):
        return {
            "question": original_question,
            "type": "top_skills",
            "data": top_skills(limit),
        }

    # Top locations
    if any(word in q for word in [
        "location",
        "city",
        "place",
    ]):
        return {
            "question": original_question,
            "type": "top_locations",
            "data": top_locations(limit),
        }

    # Salary insights
    if any(word in q for word in [
        "salary",
        "pay",
        "package",
        "compensation",
    ]):
        return {
            "question": original_question,
            "type": "salary_insights",
            "data": salary_insights(limit),
        }

    # Top job roles
    if any(word in q for word in [
        "job",
        "role",
        "position",
        "title",
    ]):
        return {
            "question": original_question,
            "type": "top_roles",
            "data": top_roles(limit),
        }

    # Unsupported question
    return {
        "question": original_question,
        "type": "general_help",
        "answer": (
            "I can help with engineering student roadmaps for "
            "CSE, IT, ECE, Electrical, Mechanical, Civil and "
            "AI/Data Science. I can also help with Python, Java, "
            "C++, SQL, DBMS, mathematics, DSA, Git/GitHub, "
            "projects, AI/ML and internship preparation. "
            "For workforce analytics, ask about top skills, "
            "job roles, locations or salary insights."
        ),
    }


# =====================================================
# MAIN TEST
# =====================================================

if __name__ == "__main__":

    print("\nNextHorizon Workforce Agent")
    print("\nDataset:", DATA_PATH)

    test_questions = [
        "What are the top 5 skills?",
        "Create a learning roadmap for an ECE second-year student.",
        "What should a CSE first-year student learn?",
        "Give me a roadmap for Electrical Engineering students.",
        "What should a Mechanical third-year student learn?",
        "Give me a Civil Engineering roadmap.",
        "Create an AI Data Science fourth-year roadmap.",
        "Give me an AI ML learning sequence.",
        "What should an AI engineering second-year student learn?",
        "Create a CSE fourth-year roadmap.",
        "Give me a Mechanical first-year roadmap.",
    ]

    for question in test_questions:

        print("\n" + "=" * 70)
        print("QUESTION:", question)
        print("=" * 70)

        result = answer_query(question)

        print("TYPE:", result.get("type"))

        if result.get("type") == "student_guidance":

            data = result["data"]

            print("TITLE:", data["title"])
            print("ANSWER:", data["answer"])

            for section in data["sections"]:

                print("\n", section["heading"])

                for item in section["items"]:
                    print("-", item)

        else:
            print(result)
