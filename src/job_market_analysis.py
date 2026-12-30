
import boto3
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# -----------------------------------
# AWS AND S3 CONFIGURATION
# -----------------------------------

AWS_REGION = "ap-southeast-2"
BUCKET_NAME = "ai-job-market-intelligence-archana"

INPUT_PATH = f"s3a://{BUCKET_NAME}/parquet/"
OUTPUT_PATH = f"s3a://{BUCKET_NAME}/job-market-insights/"

# -----------------------------------
# LOAD AWS CREDENTIALS
# -----------------------------------

session = boto3.Session(region_name=AWS_REGION)
credentials = session.get_credentials()
if credentials is None:
    raise RuntimeError("AWS credentials not found!")

frozen_credentials = credentials.get_frozen_credentials()

print("AWS credentials loaded successfully.")

# -----------------------------------
# CREATE SPARK SESSION
# -----------------------------------

spark = (
    SparkSession.builder
    .appName("NextHorizon_Workforce_Analytics")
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

hadoop_conf = spark.sparkContext._jsc.hadoopConfiguration()

hadoop_conf.set("fs.s3a.access.key", frozen_credentials.access_key)
hadoop_conf.set("fs.s3a.secret.key", frozen_credentials.secret_key)

if frozen_credentials.token:
    hadoop_conf.set("fs.s3a.session.token", frozen_credentials.token)
    hadoop_conf.set(
        "fs.s3a.aws.credentials.provider",
        "org.apache.hadoop.fs.s3a.TemporaryAWSCredentialsProvider"
    )
else:
    hadoop_conf.set(
        "fs.s3a.aws.credentials.provider",
        "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider"
    )

try:

    # -----------------------------------
    # READ PARQUET DATA
    # -----------------------------------

    print("\nReading job market data from S3...")

    df = spark.read.parquet(INPUT_PATH)

    total_records = df.count()

    print("Data loaded successfully!")
    print("Total job records:", total_records)

    # -----------------------------------
    # DATA CLEANING
    # -----------------------------------

    for column_name in ["title", "company_name", "location",
                        "currency", "tags_and_skills"]:
        if column_name in df.columns:
            df = df.withColumn(
                column_name,
                F.trim(F.col(column_name))
            )

    # -----------------------------------
    # 1. TOP JOB TITLES
    # -----------------------------------

    print("\n1. Analyzing top job titles...")

    top_jobs = (
        df.filter(
            F.col("title").isNotNull() &
            (F.col("title") != "")
        )
        .groupBy("title")
        .agg(F.count("*").alias("job_count"))
        .orderBy(F.desc("job_count"))
        .limit(10)
    )

    top_jobs.show(truncate=False)

    top_jobs.write.mode("overwrite").parquet(
        OUTPUT_PATH + "top_job_titles/"
    )

    # -----------------------------------
    # 2. TOP HIRING COMPANIES
    # -----------------------------------

    print("\n2. Analyzing top hiring companies...")

    top_companies = (
        df.filter(
            F.col("company_name").isNotNull() &
            (F.col("company_name") != "")
        )
        .groupBy("company_name")
        .agg(F.count("*").alias("job_count"))
        .orderBy(F.desc("job_count"))
        .limit(10)
    )

    top_companies.show(truncate=False)

    top_companies.write.mode("overwrite").parquet(
        OUTPUT_PATH + "top_companies/"
    )

    # -----------------------------------
    # 3. TOP JOB LOCATIONS
    # -----------------------------------

    print("\n3. Analyzing job locations...")

    top_locations = (
        df.filter(
            F.col("location").isNotNull() &
            (F.col("location") != "")
        )
        .groupBy("location")
        .agg(F.count("*").alias("job_count"))
        .orderBy(F.desc("job_count"))
        .limit(10)
    )

    top_locations.show(truncate=False)

    top_locations.write.mode("overwrite").parquet(
        OUTPUT_PATH + "top_locations/"
    )

    # -----------------------------------
    # 4. SALARY ANALYSIS BY JOB ROLE
    # -----------------------------------

    print("\n4. Analyzing salary by job role...")

    salary_data = df.filter(
        F.col("title").isNotNull() &
        F.col("minimum_salary").isNotNull() &
        F.col("maximum_salary").isNotNull() &
        (F.col("minimum_salary") > 0) &
        (F.col("maximum_salary") > 0)
    )

    salary_analysis = (
        salary_data
        .groupBy("title", "currency")
        .agg(
            F.count("*").alias("job_count"),
            F.round(
                F.avg("minimum_salary"), 2
            ).alias("average_minimum_salary"),
            F.round(
                F.avg("maximum_salary"), 2
            ).alias("average_maximum_salary")
        )
        .orderBy(F.desc("job_count"))
    )

    salary_analysis.show(20, truncate=False)

    salary_analysis.write.mode("overwrite").parquet(
        OUTPUT_PATH + "salary_by_role/"
    )

    # -----------------------------------
    # 5. MOST DEMANDED SKILLS
    # -----------------------------------

    print("\n5. Analyzing demanded skills...")

    skills = (
        df.filter(
            F.col("tags_and_skills").isNotNull()
        )
        .select(
            F.explode(
                F.split(F.col("tags_and_skills"), ",")
            ).alias("skill")
        )
        .withColumn("skill", F.trim(F.col("skill")))
        .filter(
            (F.col("skill") != "") &
            F.col("skill").isNotNull()
        )
    )

    top_skills = (
        skills
        .groupBy("skill")
        .agg(F.count("*").alias("demand_count"))
        .orderBy(F.desc("demand_count"))
        .limit(20)
    )

    top_skills.show(20, truncate=False)

    top_skills.write.mode("overwrite").parquet(
        OUTPUT_PATH + "demanded_skills/"
    )

    # -----------------------------------
    # 6. EXPERIENCE DISTRIBUTION
    # -----------------------------------

    print("\n6. Analyzing experience requirements...")

    experience_data = (
        df.filter(
            F.col("minimum_experience").isNotNull() &
            (F.col("minimum_experience") >= 0)
        )
        .withColumn(
            "experience_level",
            F.when(
                F.col("minimum_experience") <= 2,
                "Entry Level (0-2 years)"
            )
            .when(
                F.col("minimum_experience") <= 5,
                "Junior/Mid Level (3-5 years)"
            )
            .when(
                F.col("minimum_experience") <= 10,
                "Mid/Senior Level (6-10 years)"
            )
            .otherwise("Senior Level (10+ years)")
        )
    )

    experience_analysis = (
        experience_data
        .groupBy("experience_level")
        .agg(F.count("*").alias("job_count"))
        .orderBy(F.desc("job_count"))
    )

    experience_analysis.show(truncate=False)

    experience_analysis.write.mode("overwrite").parquet(
        OUTPUT_PATH + "experience_distribution/"
    )

    # -----------------------------------
    # COMPLETION
    # -----------------------------------

    print("\n====================================")
    print("JOB MARKET ANALYSIS COMPLETED!")
    print("====================================")

    print("Total records analyzed:", total_records)
    print("Results uploaded to:")
    print(OUTPUT_PATH)

finally:
    spark.stop()
    print("Spark session stopped.")
