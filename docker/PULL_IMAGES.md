# Pull All Required Docker Images

This document provides commands to pull all Docker images needed for the full Hadoop ecosystem.

## Current Images (Already Downloaded)
```bash
docker images
```

Current:
- bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8
- bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8
- provectuslabs/kafka-ui:latest

## Pull All Images

### Option 1: Pull All at Once (Recommended)
```powershell
cd C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker
docker-compose -f docker-compose-full.yml pull
```

### Option 2: Pull Individual Images

#### Hadoop Ecosystem
```bash
# HDFS
docker pull bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8
docker pull bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8

# YARN
docker pull bde2020/hadoop-resourcemanager:2.0.0-hadoop3.2.1-java8
docker pull bde2020/hadoop-nodemanager:2.0.0-hadoop3.2.1-java8
docker pull bde2020/hadoop-historyserver:2.0.0-hadoop3.2.1-java8
```

#### Hive
```bash
docker pull bde2020/hive-metastore-postgresql:2.3.0
docker pull bde2020/hive:2.3.2-postgresql-metastore
```

#### HBase
```bash
docker pull bde2020/hbase-master:1.0.0-hbase1.2.6
docker pull bde2020/hbase-regionserver:1.0.0-hbase1.2.6
```

#### Spark
```bash
docker pull bde2020/spark-master:3.3.0-hadoop3.3
docker pull bde2020/spark-worker:3.3.0-hadoop3.3
```

#### Notebooks
```bash
docker pull bde2020/zeppelin:0.0.1
# Jupyter built from local Dockerfile
```

#### Kafka
```bash
docker pull apache/kafka:latest
docker pull provectuslabs/kafka-ui:latest
```

#### Airflow
```bash
docker pull postgres:13
docker pull apache/airflow:2.8.0-python3.11
# Airflow built from local Dockerfile
```

## Check Downloaded Images
```bash
docker images
```

## Image Sizes (Approximate)
- Hadoop images: ~565MB each (compressed)
- Spark images: ~400MB each
- Hive images: ~500MB each
- HBase images: ~600MB each
- Kafka: ~150MB
- PostgreSQL: ~100MB
- Airflow: ~1GB
- Zeppelin: ~800MB

**Total disk space needed: ~8-10 GB**

## Start Full Stack
After pulling all images:
```powershell
cd C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker
docker-compose -f docker-compose-full.yml up -d
```

## Access Services

### Web Interfaces
- HDFS Namenode: http://localhost:9870
- YARN ResourceManager: http://localhost:8088
- MapReduce History Server: http://localhost:8188
- Spark Master: http://localhost:8080
- Spark Worker: http://localhost:8081
- Zeppelin Notebook: http://localhost:8082
- Jupyter Lab: http://localhost:8888 (token: lab)
- HBase Master: http://localhost:16010
- Hive Server: http://localhost:10002
- Kafka UI: http://localhost:8090
- Airflow: http://localhost:8083 (admin/admin)

### Command Line Access
```bash
# HDFS
docker exec -it namenode bash

# Hive
docker exec -it hive-server bash
beeline -u jdbc:hive2://localhost:10000

# HBase
docker exec -it hbase-master bash
hbase shell

# Spark
docker exec -it spark-master bash
spark-shell

# Kafka
docker exec -it kafka bash
kafka-console-producer.sh --topic test --bootstrap-server localhost:9092
```

## Available Tools in Full Stack

### Processing
- MapReduce (via Hadoop)
- Spark (batch and streaming)
- Hive (SQL on Hadoop)
- HBase (NoSQL database)

### Storage
- HDFS (distributed file system)
- HBase (column-oriented storage)

### Streaming
- Kafka (message broker)
- Spark Streaming

### Workflow
- Airflow (workflow orchestration)

### Interactive
- Zeppelin (notebook with Spark integration)
- Jupyter (notebook with PySpark)
- Hive (SQL interface)
- HBase Shell (NoSQL queries)

## Ports Summary
```
9000  - HDFS RPC
9870  - HDFS Namenode UI
9864  - HDFS Datanode UI
8088  - YARN ResourceManager UI
8042  - YARN NodeManager UI
8188  - MapReduce History Server UI
7077  - Spark Master
8080  - Spark Master UI
8081  - Spark Worker UI
8082  - Zeppelin UI
8083  - Airflow UI
8888  - Jupyter Lab
9092  - Kafka Internal
9094  - Kafka External
8090  - Kafka UI
10000 - Hive Server (JDBC)
10002 - Hive Server UI
9083  - Hive Metastore
16010 - HBase Master UI
16030 - HBase RegionServer UI
```

## Minimal vs Full Setup

### Minimal (Current - 2 containers)
- namenode
- datanode

**Use for:** Basic HDFS operations, MapReduce jobs

### Full (19 containers)
- namenode, datanode, resourcemanager, nodemanager, historyserver
- hive-metastore-db, hive-metastore, hive-server
- hbase-master, hbase-regionserver
- spark-master, spark-worker
- zeppelin, jupyter
- kafka, kafka-ui
- postgres, airflow-init, airflow-webserver, airflow-scheduler

**Use for:** Complete big data ecosystem with SQL, NoSQL, streaming, notebooks, and workflows
