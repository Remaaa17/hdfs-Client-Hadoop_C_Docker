# Hadoop Ecosystem Tools Reference

Complete guide to all tools available in the full Big Data stack.

## Table of Contents
1. [HDFS - Distributed File System](#hdfs)
2. [YARN - Resource Manager](#yarn)
3. [MapReduce - Batch Processing](#mapreduce)
4. [Hive - SQL on Hadoop](#hive)
5. [HBase - NoSQL Database](#hbase)
6. [Spark - Fast Processing](#spark)
7. [Kafka - Message Broker](#kafka)
8. [Zeppelin - Notebook](#zeppelin)
9. [Jupyter - Python Notebook](#jupyter)
10. [Airflow - Workflow Orchestration](#airflow)

---

## HDFS

### Access
```bash
docker exec -it namenode bash
```

### Common Commands
```bash
# List files
hdfs dfs -ls /
hdfs dfs -ls -R /
hdfs dfs -ls -h /

# File operations
hdfs dfs -put localfile.txt /
hdfs dfs -get /file.txt ./
hdfs dfs -cat /file.txt
hdfs dfs -tail /file.txt
hdfs dfs -head /file.txt

# Directory operations
hdfs dfs -mkdir /newfolder
hdfs dfs -mkdir -p /path/to/folder
hdfs dfs -rm /file.txt
hdfs dfs -rm -r /folder

# Copy/Move
hdfs dfs -cp /src /dst
hdfs dfs -mv /old /new

# Disk usage
hdfs dfs -du -h /
hdfs dfs -df -h

# Permissions
hdfs dfs -chmod 755 /file
hdfs dfs -chown user:group /file

# Admin
hdfs dfsadmin -report
hdfs dfsadmin -safemode get
hdfs fsck / -files -blocks -locations
```

### Web UI
- Namenode: http://localhost:9870
- Datanode: http://localhost:9864

---

## YARN

### Access
```bash
docker exec -it resourcemanager bash
```

### Common Commands
```bash
# List applications
yarn application -list
yarn application -list -appStates ALL

# Application status
yarn application -status <application_id>

# Kill application
yarn application -kill <application_id>

# Node info
yarn node -list
yarn node -status <node_id>

# Queue info
yarn queue -status default

# Logs
yarn logs -applicationId <application_id>
```

### Web UI
- ResourceManager: http://localhost:8088
- NodeManager: http://localhost:8042
- History Server: http://localhost:8188

---

## MapReduce

### Access
```bash
docker exec -it namenode bash
```

### Common Examples
```bash
# WordCount
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output

# Pi calculation
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar pi 10 1000

# TeraGen (generate data)
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar teragen 1000000 /teragen-output

# TeraSort
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar terasort /teragen-output /terasort-output

# View results
hdfs dfs -cat /output/part-r-00000 | head -20
hdfs dfs -cat /output/part-r-00000 | sort -k2 -nr | head -50
```

### Available Examples
```bash
# List all examples
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar
```

Examples include: wordcount, pi, teragen, terasort, grep, sudoku, etc.

---

## Hive

### Access
```bash
docker exec -it hive-server bash
beeline -u jdbc:hive2://localhost:10000
```

### Common Commands
```sql
-- Database operations
SHOW DATABASES;
CREATE DATABASE mydb;
USE mydb;
DROP DATABASE mydb;

-- Table operations
SHOW TABLES;
CREATE TABLE users (
    id INT,
    name STRING,
    age INT
) ROW FORMAT DELIMITED FIELDS TERMINATED BY ',';

-- Load data
LOAD DATA LOCAL INPATH '/tmp/data.csv' INTO TABLE users;
LOAD DATA INPATH '/hdfs/path/data.csv' INTO TABLE users;

-- Query data
SELECT * FROM users;
SELECT name, age FROM users WHERE age > 25;
SELECT age, COUNT(*) FROM users GROUP BY age;

-- Partitioned tables
CREATE TABLE sales (
    product STRING,
    amount DOUBLE
) PARTITIONED BY (year INT, month INT);

-- External tables (read HDFS directly)
CREATE EXTERNAL TABLE ext_data (
    col1 STRING,
    col2 INT
) LOCATION '/hdfs/external/path';

-- Join tables
SELECT u.name, o.amount
FROM users u
JOIN orders o ON u.id = o.user_id;
```

### HiveQL to MapReduce
```sql
-- This runs as MapReduce job
SELECT category, AVG(price)
FROM products
GROUP BY category;
```

### Web UI
- HiveServer2: http://localhost:10002

---

## HBase

### Access
```bash
docker exec -it hbase-master bash
hbase shell
```

### Common Commands
```ruby
# List tables
list

# Create table
create 'users', 'personal', 'contact'

# Put data
put 'users', 'row1', 'personal:name', 'John'
put 'users', 'row1', 'personal:age', '30'
put 'users', 'row1', 'contact:email', 'john@email.com'

# Get data
get 'users', 'row1'
get 'users', 'row1', 'personal:name'

# Scan table
scan 'users'
scan 'users', {LIMIT => 10}
scan 'users', {COLUMNS => 'personal'}

# Delete data
delete 'users', 'row1', 'personal:age'
deleteall 'users', 'row1'

# Table operations
describe 'users'
disable 'users'
enable 'users'
drop 'users'

# Count rows
count 'users'

# Filter scans
scan 'users', {FILTER => "ValueFilter(=, 'binary:John')"}
```

### Web UI
- HBase Master: http://localhost:16010
- RegionServer: http://localhost:16030

---

## Spark

### Access
```bash
docker exec -it spark-master bash
```

### Spark Shell (Scala)
```bash
spark-shell --master spark://spark-master:7077

# Example
val data = sc.textFile("hdfs://namenode:9000/input.txt")
val counts = data.flatMap(line => line.split(" "))
                .map(word => (word, 1))
                .reduceByKey(_ + _)
counts.saveAsTextFile("hdfs://namenode:9000/output")
```

### PySpark (Python)
```bash
pyspark --master spark://spark-master:7077

# Example
data = sc.textFile("hdfs://namenode:9000/input.txt")
counts = data.flatMap(lambda line: line.split(" ")) \
             .map(lambda word: (word, 1)) \
             .reduceByKey(lambda a, b: a + b)
counts.saveAsTextFile("hdfs://namenode:9000/output")
```

### Spark Submit
```bash
spark-submit \
  --master spark://spark-master:7077 \
  --deploy-mode client \
  --executor-memory 2G \
  --total-executor-cores 4 \
  /opt/spark-apps/wordcount.py
```

### Spark SQL
```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Example") \
    .master("spark://spark-master:7077") \
    .getOrCreate()

df = spark.read.csv("hdfs://namenode:9000/data.csv", header=True)
df.show()
df.filter(df.age > 25).show()
df.groupBy("category").count().show()
```

### Web UI
- Spark Master: http://localhost:8080
- Spark Worker: http://localhost:8081

---

## Kafka

### Access
```bash
docker exec -it kafka bash
```

### Common Commands
```bash
# Create topic
kafka-topics.sh --create \
  --topic mytopic \
  --bootstrap-server localhost:9092 \
  --partitions 3 \
  --replication-factor 1

# List topics
kafka-topics.sh --list --bootstrap-server localhost:9092

# Describe topic
kafka-topics.sh --describe \
  --topic mytopic \
  --bootstrap-server localhost:9092

# Produce messages
kafka-console-producer.sh \
  --topic mytopic \
  --bootstrap-server localhost:9092

# Consume messages
kafka-console-consumer.sh \
  --topic mytopic \
  --from-beginning \
  --bootstrap-server localhost:9092

# Consumer groups
kafka-consumer-groups.sh --list --bootstrap-server localhost:9092
kafka-consumer-groups.sh --describe --group mygroup --bootstrap-server localhost:9092

# Delete topic
kafka-topics.sh --delete --topic mytopic --bootstrap-server localhost:9092
```

### Python Producer/Consumer
```python
from kafka import KafkaProducer, KafkaConsumer

# Producer
producer = KafkaProducer(bootstrap_servers='localhost:9094')
producer.send('mytopic', b'Hello Kafka')

# Consumer
consumer = KafkaConsumer('mytopic', bootstrap_servers='localhost:9094')
for message in consumer:
    print(message.value)
```

### Web UI
- Kafka UI: http://localhost:8090

---

## Zeppelin

### Access
Web UI: http://localhost:8082

### Features
- Interactive notebooks
- Multiple interpreters (Spark, Python, SQL, Shell)
- Visualizations
- Scheduled jobs
- Collaboration

### Spark in Zeppelin
```scala
%spark
val data = sc.textFile("hdfs://namenode:9000/input.txt")
data.count()
```

### Python in Zeppelin
```python
%python
import pandas as pd
df = pd.read_csv('/tmp/data.csv')
print(df.head())
```

### SQL in Zeppelin
```sql
%sql
SELECT * FROM users LIMIT 10
```

---

## Jupyter

### Access
Web UI: http://localhost:8888 (token: lab)

### PySpark in Jupyter
```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("JupyterExample") \
    .master("spark://spark-master:7077") \
    .config("spark.executor.memory", "2g") \
    .getOrCreate()

df = spark.read.text("hdfs://namenode:9000/input.txt")
df.show()
```

### HDFS Access
```python
import subprocess

result = subprocess.run(
    ["hdfs", "dfs", "-ls", "/"],
    capture_output=True,
    text=True
)
print(result.stdout)
```

### Kafka Access
```python
from kafka import KafkaProducer, KafkaConsumer

producer = KafkaProducer(bootstrap_servers='kafka:9092')
producer.send('test', b'Hello from Jupyter')
```

---

## Airflow

### Access
Web UI: http://localhost:8083
- Username: admin
- Password: admin

### DAG Example
```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'hdfs_pipeline',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False
)

upload_task = BashOperator(
    task_id='upload_to_hdfs',
    bash_command='hdfs dfs -put /tmp/data.csv /input/',
    dag=dag
)

process_task = BashOperator(
    task_id='run_mapreduce',
    bash_command='hadoop jar wordcount.jar /input /output',
    dag=dag
)

upload_task >> process_task
```

### Create DAG
1. Place DAG file in `./airflow/dags/`
2. Wait for Airflow to detect it
3. Enable DAG in UI
4. Trigger manually or wait for schedule

---

## Integration Examples

### HDFS → Spark → HDFS
```python
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("spark://spark-master:7077").getOrCreate()
df = spark.read.text("hdfs://namenode:9000/input.txt")
processed = df.filter(df.value.contains("important"))
processed.write.text("hdfs://namenode:9000/output")
```

### HDFS → Hive → Spark
```sql
-- In Hive
CREATE EXTERNAL TABLE data
LOCATION 'hdfs://namenode:9000/data/';

-- In Spark
spark.sql("SELECT * FROM data WHERE col > 100").show()
```

### Kafka → Spark Streaming → HDFS
```python
from pyspark.streaming.kafka import KafkaUtils

stream = KafkaUtils.createStream(ssc, "kafka:9092", "group", {"topic": 1})
stream.map(lambda x: x[1]).saveAsTextFiles("hdfs://namenode:9000/stream")
```

### Airflow Orchestration
```python
hdfs_task >> hive_task >> spark_task >> kafka_task
```

---

## Quick Reference

| Tool | Purpose | Access | UI Port |
|------|---------|--------|---------|
| HDFS | Distributed Storage | namenode | 9870 |
| YARN | Resource Manager | resourcemanager | 8088 |
| MapReduce | Batch Processing | namenode | 8188 |
| Hive | SQL on Hadoop | hive-server | 10002 |
| HBase | NoSQL Database | hbase-master | 16010 |
| Spark | Fast Processing | spark-master | 8080 |
| Kafka | Message Broker | kafka | 8090 |
| Zeppelin | Notebook | web | 8082 |
| Jupyter | Python Notebook | web | 8888 |
| Airflow | Workflows | web | 8083 |

## System Requirements

### Minimal (HDFS only)
- 4 GB RAM
- 10 GB disk
- 2 containers

### Full Stack
- 16 GB RAM (recommended 32 GB)
- 50 GB disk
- 19 containers
