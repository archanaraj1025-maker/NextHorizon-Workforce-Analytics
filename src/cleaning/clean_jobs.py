
from pathlib import Path
from datetime import datetime
import json
import re
import pandas as pd

SOURCE_FILE = Path("data/raw/jobs_source.xlsx")
OUTPUT_FILE = Path("data/processed/jobs_cleaned.csv")
REPORT_FILE = Path("data/output/cleaning_report.json")

NUMERIC_COLUMNS = [
    "reviews_count",
    "aggregate_rating",
    "minimum_salary",
    "maximum_salary",
    "minimum_experience",
    "maximum_experience",
]


def standardize_column_name(column):
    """Convert column names to lowercase snake_case."""
    name = str(column).strip()
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    name = re.sub(r"[^A-Za-z0-9]+", "_", name)
    return name.strip("_").lower()


def main():
    print("CareerPulse AI - Data Cleaning")
    print("-" * 40)

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE}"
        )

    # 1. Load the original dataset
    df = pd.read_excel(SOURCE_FILE)
    original_rows = len(df)

    # 2. Standardize column names
    df.columns = [
        standardize_column_name(column)
        for column in df.columns
    ]

    # Stop if standardization accidentally creates duplicate names
    if df.columns.duplicated().any():
        duplicates = df.columns[df.columns.duplicated()].tolist()
        raise ValueError(
            f"Duplicate column names after standardization: {duplicates}"
        )

    # 3. Record missing values before cleaning
    missing_before = {
        column: int(count)
        for column, count in df.isna().sum().items()
    }

    # 4. Remove leading/trailing whitespace from text columns
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        df[column] = df[column].map(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )

    # 5. Remove exact duplicate rows
    duplicates_removed = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # 6. Convert known numeric columns safely
    numeric_conversion_report = {}

    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            before_conversion = df[column].notna().sum()

            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

            after_conversion = df[column].notna().sum()
            numeric_conversion_report[column] = {
                "valid_values_before": int(before_conversion),
                "valid_values_after": int(after_conversion),
                "new_missing_values": int(
                    df[column].isna().sum()
                    - missing_before.get(column, 0)
                ),
            }

    # 7. Save cleaned data and report
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    report = {
        "project": "CareerPulse AI",
        "cleaned_at": datetime.now().isoformat(timespec="seconds"),
        "source_file": str(SOURCE_FILE),
        "output_file": str(OUTPUT_FILE),
        "original_rows": int(original_rows),
        "duplicate_rows_removed": duplicates_removed,
        "cleaned_rows": int(len(df)),
        "rows_removed_total": int(original_rows - len(df)),
        "total_columns": int(len(df.columns)),
        "columns": list(df.columns),
        "missing_values_before": missing_before,
        "missing_values_after": {
            column: int(count)
            for column, count in df.isna().sum().items()
        },
        "numeric_conversion": numeric_conversion_report,
    }

    REPORT_FILE.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    # 8. Display summary
    print(f"Original rows: {original_rows:,}")
    print(f"Duplicate rows removed: {duplicates_removed:,}")
    print(f"Cleaned rows: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")

    print("\nCleaned column names:")
    for column in df.columns:
        print(f"  - {column}")

    print(f"\nCleaned dataset saved to: {OUTPUT_FILE}")
    print(f"Cleaning report saved to: {REPORT_FILE}")
    print("\nData cleaning completed successfully.")


if __name__ == "__main__":
    main()
