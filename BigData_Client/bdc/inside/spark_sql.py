# Runs inside the Spark container. Prints the last result as one JSON line.
import base64
import json
import os
import sys

from pyspark.sql import SparkSession

given = json.loads(base64.b64decode(os.environ["BDC_GIVEN"]).decode())
spark = SparkSession.builder.appName("Big Data Client: SQL").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
answer = {}
try:
    df = None
    for statement in given["sql"]:
        df = spark.sql(statement)
    rows = df.take(given["limit"] + 1)

    def plain(v):
        if v is None or isinstance(v, (bool, int, float, str)):
            return v
        if isinstance(v, (bytes, bytearray)):
            return v.hex()
        if hasattr(v, "asDict"):
            return json.dumps(v.asDict(True), default=str)
        if isinstance(v, (list, dict)):
            return json.dumps(v, default=lambda x: x.asDict(True) if hasattr(x, "asDict") else str(x))
        return str(v)

    answer = {"columns": df.columns, "types": [t for _, t in df.dtypes],
              "rows": [[plain(v) for v in r] for r in rows[:given["limit"]]], "more": len(rows) > given["limit"]}
except Exception as e:
    text = getattr(e, "desc", None) or str(e)
    answer = {"error": text.split("\n\tat ")[0].split("JVM stacktrace")[0].strip()[:2000]}
sys.stdout.write("@@BDC" + json.dumps(answer) + "\n")
sys.stdout.flush()
spark.stop()
