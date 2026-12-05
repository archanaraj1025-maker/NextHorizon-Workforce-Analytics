
import sys
import boto3

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum, when
from pyspark.sql.types import NumericType


# =====================================================
# 1. AWS CONFIGURATION
# =====================================================

AWS_REGION = "ap-southeast-2"

BUCKET_NAME = "ai-job-market-intelligence-archana"

S3_INPUT_PATH = f"s3a://{BUCKET_NAME}/parquet/"

S3_OUTPUT_PATH = f"s3a://{BUCKET_NAME}/analysis-results/"


# =====================================================
# 2. GET AWS CREDENTIALS FROM AWS CLI
# =====================================================

print("\nConnecting to AWS...")

aws_session = boto3.Session(region_name=AWS_REGION)

credentials = aws_session.get_credentials()

if credentials is None:
    raise RuntimeError(
        "AWS credentials not found. Run aws configure first."
    )

frozen_credentials = credentials.get_frozen_credentials()

print("AWS credentials loaded successfully.")


# =====================================================
# 3. CREATE SPARK SESSION
# =====================================================

print("\nStarting PySpark...")

spark = (
    SparkSession.builder
    .appName("AI Job Market Intelligence")
    .config(
        "spark.jars.packages",
        "org.apache.hadoop:hadoop-aws:3.5.0"
    )
    .config(
        "spark.hadoop.fs.s3a.impl",
        "org.apache.hadoop.fs.s3a.S3AFileSystem"
    )
    .config(
        "spark.hadoop.fs.s3a.endpoint.region",
        AWS_REGION
    )
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


# =====================================================
# 4. CONFIGURE S3A AUTHENTICATION
# =====================================================

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set(
    "fs.s3a.access.key",
    frozen_credentials.access_key
)

hadoop_conf.set(
    "fs.s3a.secret.key",
    frozen_credentials.secret_key
)

if frozen_credentials.token:
    hadoop_conf.set(
        "fs.s3a.session.token",
        frozen_credentials.token
    )

    hadoop_conf.set(
        "fs.s3a.aws.credentials.provider",
        "org.apache.hadoop.fs.s3a.TemporaryAWSCredentialsProvider"
    )
else:
    hadoop_conf.set(
        "fs.s3a.aws.credentials.provider",
        "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider"
    )

print("S3A authentication configured successfully.")


# =====================================================
# 5. READ PARQUET DATA FROM S3
# =====================================================

try:

    print("\nReading Parquet data from S3...")

    df = spark.read.parquet(S3_INPUT_PATH)

    print("\nParquet data loaded successfully!")

    # Show schema
    print("\n========== DATA SCHEMA ==========")

    df.printSchema()

    # Show first five records
    print("\n========== FIRST 5 RECORDS ==========")

    df.show(5, truncate=False)

    # Total rows and columns
    total_rows = df.count()
    total_columns = len(df.columns)

    print("\n========== DATASET INFORMATION ==========")

    print("Total Rows:", total_rows)
    print("Total Columns:", total_columns)


    # =================================================
    # 6. DATA QUALITY ANALYSIS
    # =================================================

    print("\n========== NULL VALUE ANALYSIS ==========")

    null_counts = df.select(
        [
            sum(
                when(col(column).isNull(), 1).otherwise(0)
            ).alias(column)
            for column in df.columns
        ]
    )

    null_counts.show(truncate=False)


    # =================================================
    # 7. NUMERICAL DATA ANALYSIS
    # =================================================

    print("\n========== NUMERICAL COLUMN SUMMARY ==========")

    numeric_columns = [
        field.name
        for field in df.schema.fields
        if isinstance(field.dataType, NumericType)
    ]

    if numeric_columns:

        df.select(*numeric_columns).describe().show(
            truncate=False
        )

    else:

        print("No numerical columns found.")


    # =================================================
    # 8. SAVE ANALYSIS RESULTS TO S3
    # =================================================

    print("\nSaving analysis summary to S3...")

    summary_df = df.describe()

    summary_df.write \
        .mode("overwrite") \
        .parquet(S3_OUTPUT_PATH)

    print("\nAnalysis summary saved successfully!")

    print("Output Location:", S3_OUTPUT_PATH)


    # =================================================
    # 9. FINAL STATUS
    # =================================================

    print("\n======================================")
    print("AI JOB MARKET INTELLIGENCE")
    print("======================================")
    print("AWS Connection       : SUCCESS")
    print("S3 Authentication    : SUCCESS")
    print("Parquet Reading      : SUCCESS")
    print("PySpark Analysis     : SUCCESS")
    print("S3 Results Upload    : SUCCESS")
    print("======================================")


except Exception as error:

    print("\nERROR OCCURRED:")
    print(str(error))

    raise

finally:

    spark.stop()
    print("\nSpark session stopped.")
