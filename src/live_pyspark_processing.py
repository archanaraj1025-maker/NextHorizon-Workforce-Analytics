from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    trim,
    when,
    lit,
    current_timestamp,
    to_timestamp
)

INPUT_FILE = "data/live/adzuna_cleaned_jobs_latest.csv"
OUTPUT_DIR = "data/live/pyspark_processed"

spark = (
    SparkSession.builder
    .appName("Live Adzuna Jobs Processing")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

print("\n========== LIVE JOB PYSPARK PROCESSING ==========")

# 1. Read cleaned CSV
df = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(INPUT_FILE)
)

print("\nOriginal record count:", df.count())

# 2. Remove records with missing titles
df = df.withColumn("title", trim(col("title")))

df = df.filter(
    col("title").isNotNull() & (col("title") != "")
)

# 3. Remove duplicate job IDs
if "job_id" in df.columns:
    df = df.dropDuplicates(["job_id"])

# 4. Handle missing company and location
for column_name in ["company_name", "location"]:
    if column_name in df.columns:
        df = df.withColumn(
            column_name,
            when(
                col(column_name).isNull() |
                (trim(col(column_name).cast("string")) == ""),
                lit("Unknown")
            ).otherwise(trim(col(column_name).cast("string")))
        )

# 5. Convert salary fields to numeric
for column_name in ["minimum_salary", "maximum_salary"]:
    if column_name in df.columns:
        df = df.withColumn(
            column_name,
            when(
                trim(col(column_name).cast("string")).rlike(r"^-?\d+(\.\d+)?$"),
                trim(col(column_name).cast("string")).cast("double")
            ).otherwise(None)
        )

# 6. Convert posting date
if "job_uploaded" in df.columns:
    df = df.withColumn(
        "job_uploaded",
        to_timestamp(
            when(
                trim(col("job_uploaded").cast("string")).rlike(r"^\d{4}-\d{2}-\d{2}"),
                trim(col("job_uploaded").cast("string"))
            ).otherwise(None)
        )
    )

# 7. Add processing timestamp
df = df.withColumn(
    "processed_at",
    current_timestamp()
)

# 8. Repartition for a single output file
df = df.coalesce(1)

print("\n========== PROCESSED DATA ==========")
print("Final record count:", df.count())

print("\nSchema:")
df.printSchema()

print("\nSample records:")
df.show(5, truncate=60)

# 9. Save as Parquet
(
    df.write
    .mode("overwrite")
    .parquet(OUTPUT_DIR)
)

print("\nParquet output saved:", OUTPUT_DIR)
print("\nLIVE JOB PYSPARK PROCESSING COMPLETED!")

spark.stop()
