
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CareerPulseAI_Parquet")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Read cleaned CSV
jobs = (
    spark.read
    .option("header", True)
    .option("multiLine", True)
    .option("inferSchema", True)
    .option("quote", '"')
    .option("escape", '"')
    .option("mode", "FAILFAST")
    .csv("data/processed/jobs_cleaned.csv")
)

# Save as Parquet
output_path = "data/processed/jobs_parquet"

jobs.write.mode("overwrite").parquet(output_path)

# Verify saved Parquet data
parquet_jobs = spark.read.parquet(output_path)

print("===== CAREERPULSE AI PARQUET REPORT =====")
print("CSV records:", jobs.count())
print("Parquet records:", parquet_jobs.count())
print("Columns:", len(parquet_jobs.columns))
print("Parquet saved at:", output_path)

spark.stop()
