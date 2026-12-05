
from pathlib import Path
from datetime import datetime
import json
import pandas as pd

SOURCE_FILE = Path("data/raw/jobs_source.xlsx")
REPORT_FILE = Path("data/output/source_validation.json")

REQUIRED_COLUMNS = [
    "title",
    "jobId",
    "tagsAndSkills",
    "jobDescription",
    "location",
]


def main():
    print("CareerPulse AI - Source Data Validation")
    print("-" * 45)

    # 1. Check whether the source file exists
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE}\n"
            "Complete Step 1.3 and try again."
        )

    print(f"Source file: {SOURCE_FILE}")
    print(f"File size: {SOURCE_FILE.stat().st_size:,} bytes")

    # 2. Read the Excel file
    df = pd.read_excel(SOURCE_FILE)

    # 3. Validate column names
    columns = [str(column).strip() for column in df.columns]
    df.columns = columns

    missing_required = [
        column for column in REQUIRED_COLUMNS
        if column not in columns
    ]

    # 4. Calculate data-quality metrics
    report = {
        "project": "CareerPulse AI",
        "source_file": str(SOURCE_FILE),
        "validated_at": datetime.now().isoformat(timespec="seconds"),
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "column_names": columns,
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_values": {
            str(column): int(count)
            for column, count in df.isna().sum().items()
        },
        "missing_required_columns": missing_required,
        "file_read_successfully": True,
    }

    # 5. Save a machine-readable report
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    # 6. Display a human-readable summary
    print("\n--- Validation Summary ---")
    print(f"Total job records: {report['total_rows']:,}")
    print(f"Total columns: {report['total_columns']}")
    print(f"Duplicate rows: {report['duplicate_rows']}")

    print("\nColumns found:")
    for column in columns:
        print(f"  - {column}")

    print("\nRequired-column check:")
    for column in REQUIRED_COLUMNS:
        status = "OK" if column in columns else "MISSING"
        print(f"  {column}: {status}")

    print("\nMissing values by column:")
    for column, count in report["missing_values"].items():
        print(f"  {column}: {count}")

    print(f"\nReport saved to: {REPORT_FILE}")

    if missing_required:
        print("\nWARNING: Some required columns are missing.")
    else:
        print("\nSource validation completed successfully.")


if __name__ == "__main__":
    main()
