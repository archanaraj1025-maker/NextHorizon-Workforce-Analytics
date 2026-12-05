
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("CareerPulseAI_Parquet_Verification")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

parquet_path = "data/processed/jobs_parquet"

# Read Parquet data
df = spark.read.parquet(parquet_path)

# Verify records and schema
print("\n===== PARQUET VERIFICATION =====")

print("Total records:", df.count())
print("Total columns:", len(df.columns))

print("\n===== DATA TYPES =====")
df.printSchema()

print("\n===== SAMPLE RECORDS =====")
df.select(
    "title",
    "company_name",
    "location"
).show(5, truncate=False)

spark.stop()

print("\nParquet verification completed!")
