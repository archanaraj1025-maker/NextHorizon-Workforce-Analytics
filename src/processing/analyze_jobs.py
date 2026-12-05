
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Start Spark
spark = (
    SparkSession.builder
    .appName("CareerPulseAI_JobAnalysis")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Read the cleaned dataset
file_path = "data/processed/jobs_cleaned.csv"

jobs = (
    spark.read
    .option("header", True)
    .option("multiLine", True)
    .option("inferSchema", True)
    .option("quote", '"')
    .option("escape", '"')
    .option("mode", "FAILFAST")
    .csv(file_path)
)
# Display dataset information
print("\n===== CAREERPULSE AI: JOB DATA ANALYSIS =====")
print("Total rows:", jobs.count())
print("Total columns:", len(jobs.columns))

print("\n===== COLUMN NAMES AND DATA TYPES =====")
jobs.printSchema()

print("\n===== SAMPLE JOBS =====")
jobs.select("title", "location", "company_name").show(5, truncate=40)

# Check missing values in important columns
print("\n===== MISSING VALUE CHECK =====")

for column_name in ["title", "job_id", "location"]:
    missing_count = jobs.filter(
        F.col(column_name).isNull()
        | (F.trim(F.col(column_name).cast("string")) == "")
    ).count()

    print(f"{column_name}: {missing_count} missing values")

spark.stop()
print("\nCareerPulse AI Spark analysis completed!")
