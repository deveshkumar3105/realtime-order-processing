from pathlib import Path
from pyspark.sql import SparkSession

# Resolve project directory
project_dir = Path(__file__).resolve().parent.parent
output_path = project_dir / "output"

# Initialize Spark
spark = (
    SparkSession.builder
    .appName("InspectParquetOutput")
    .getOrCreate()
)

try:
    # Read Parquet output
    df = spark.read.parquet(str(output_path))

    print("\n========== SCHEMA ==========")
    df.printSchema()

    print("\n========== RECORDS ==========")
    df.show(truncate=False)

    print("\n========== SUMMARY ==========")
    print(f"Total records: {df.count()}")

    print("\n========== COLUMNS ==========")
    print(df.columns)

finally:
    spark.stop()