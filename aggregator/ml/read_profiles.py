"""Read the profiles table with Spark """

import os
from pyspark.sql import DataFrame, SparkSession

# Where Dockerfile.spark saved the JDBC driver
JDBC_JAR = "/opt/jars/postgresql.jar"

# Starts Spark in local mode, using all CPU cores of the container
def get_spark() -> SparkSession:
    return (
        SparkSession.builder
        .appName("horizontal-aggregator-ml")
        .master("local[*]")
        .config("spark.driver.memory", "2g")
        .config("spark.jars", JDBC_JAR)
        .getOrCreate()
    )

def database_connection() -> dict:
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5433")
    return {
        "url": f"jdbc:postgresql://{host}:{port}/{os.environ['POSTGRES_DB']}",
        "driver": "org.postgresql.Driver",
        "user": os.environ["POSTGRES_USER"],
        "password": os.environ["POSTGRES_PASSWORD"],
    }

# Reads the profiles table into a Spark DataFrame
def read_profiles(spark: SparkSession) -> DataFrame:
    return (
        spark.read.format("jdbc")
        .options(**database_connection())
        .option("dbtable", "profiles")
        .load()
    )

def write_table(df: DataFrame, table: str) -> None:
    (
        df.write.format("jdbc")
        .options(**database_connection())
        .option("dbtable", table)
        .option("truncate", "true")
        .mode("overwrite")
        .save()
    )
        
        
        
if __name__ == "__main__":
    spark = get_spark()
    profiles = read_profiles(spark)
    print("Profiles:", profiles.count())
    spark.stop()