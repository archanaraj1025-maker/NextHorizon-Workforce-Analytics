
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("AI Job Market Intelligence")
    .config(
        "spark.jars.packages",
        "org.apache.hadoop:hadoop-aws:3.5.0"
    )
    .config(
        "spark.hadoop.fs.s3a.aws.credentials.provider",
        "software.amazon.awssdk.auth.credentials.DefaultCredentialsProvider"
    )
    .config(
        "spark.hadoop.fs.s3a.endpoint.region",
        "ap-southeast-2"
    )
    .getOrCreate()
)

s3_path = (
    "s3a://ai-job-market-intelligence-archana/"
    "parquet/part-00000-b1e9d414-6896-4d0f-8e3d-f6ee6efe2ad1-c000.snappy.parquet"
)

print("Reading data from AWS S3...")

df = spark.read.parquet(s3_path)

print("SUCCESS: Connected to AWS S3!")
df.printSchema()
df.show(10, truncate=False)

print("Total rows:", df.count())

spark.stop()
