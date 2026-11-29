'''
{
    "order_id": "ORD001",
    "customer_id": "C001",
    "product": "Laptop",
    "category": "Electronics",
    "quantity": 8,
    "price": 89828,
    "event_time": "2026-11-27T14:54:15.824403"
}
'''

from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, IntegerType, StringType

spark = SparkSession.builder.appName("StreamingLoads").getOrCreate()

dataSchema = StructType([
    StructField('order_id',StringType(),True),
    StructField('customer_id',StringType(),True),
    StructField('product',StringType(),True),
    StructField('category',StringType(),True),
    StructField('quantity',IntegerType(),True),
    StructField('price',IntegerType(),True),
    StructField('event_time',StringType(),True)
])

# Paths to input output and checkpoint
dataPath = Path(__file__).resolve().parent.parent/ "data" / "incoming" 
outputPath = Path(__file__).resolve().parent.parent/ "output"
checkpointPath = Path(__file__).resolve().parent.parent/ "checkpoints"

data = spark.readStream.schema(dataSchema).option("multiline", "true").json(str(dataPath))

res = data.writeStream.format("parquet").outputMode("append").option("path",outputPath).option("checkpointLocation", checkpointPath).start()

res.awaitTermination()