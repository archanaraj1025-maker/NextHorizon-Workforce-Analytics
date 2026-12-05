import subprocess
import sys

scripts = [
    "src/job_matching.py",
    "src/skill_gap_analysis.py",
    "src/career_roadmap.py"
]

for script in scripts:
    print("\n" + "=" * 60)
    print(f"Running: {script}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, script],
        check=True
    )

print("\nAI/ML PIPELINE COMPLETED SUCCESSFULLY!")
print("All output files are available in the outputs folder.")