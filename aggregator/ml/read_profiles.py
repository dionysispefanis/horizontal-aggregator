"""Read the profiles table with Spark and count the rows."""

import os
from pyspark.sql import DataFrame, SparkSession

# Where Dockerfile.spark saved the JDBC driver
JDBC_JAR = "/opt/jars/postgresql.jar"

# Starts Spark in local mode, using all CPU cores of the container
def get_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("smarthelix-ml")
        .master("local[*]")
        .config("spark.driver.memory", "2g")
        .config("spark.jars", JDBC_JAR)
        .getOrCreate()
    )

# Reads the profiles table into a Spark DataFrame
def read_profiles(spark: SparkSession) -> DataFrame:
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5433")
    url = f"jdbc:postgresql://{host}:{port}/{os.environ['POSTGRES_DB']}"
    return (
        spark.read.format("jdbc")
        .option("url", url)
        .option("driver", "org.postgresql.Driver")
        .option("dbtable", "profiles")
        .option("user", os.environ["POSTGRES_USER"])
        .option("password", os.environ["POSTGRES_PASSWORD"])
        .load()
    )

if __name__ == "__main__":
    spark = get_spark()
    profiles = read_profiles(spark)
    print("Profiles:", profiles.count())
    spark.stop()