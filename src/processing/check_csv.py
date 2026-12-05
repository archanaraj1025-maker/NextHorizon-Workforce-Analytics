import csv
from pathlib import Path

file_path = Path("data/processed/jobs_cleaned.csv")

required_columns = ["title", "job_id", "location"]

row_count = 0
missing_counts = {column: 0 for column in required_columns}

with file_path.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    print("CSV columns:", len(reader.fieldnames or []))
    print("Has expected columns:", all(
        column in (reader.fieldnames or [])
        for column in required_columns
    ))

    for row in reader:
        row_count += 1

        for column in required_columns:
            value = row.get(column)
            if value is None or not value.strip():
                missing_counts[column] += 1

print("\n===== CSV VALIDATION =====")
print("Logical data rows:", row_count)
print("Missing values:", missing_counts)