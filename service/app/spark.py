import os
from pyspark.sql import SparkSession


def create_spark_session():
    master = os.getenv("SPARK_MASTER", "spark://localhost:7077")

    spark = (
        SparkSession.builder
        .appName("Project4_Data_API")
        .master(master)
        .config("spark.cores.max", "1")
        .getOrCreate()
    )

    return spark
