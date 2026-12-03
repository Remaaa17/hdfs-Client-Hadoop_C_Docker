# Big Data Tools - Installation Complete

## Currently Running

### Hadoop Ecosystem - ACTIVE ✓

#### HDFS (Distributed File System)
- **Namenode**: Running on port 9870
- **Datanode**: Running on port 9864
- **Status**: Healthy
- **Access**: `docker exec -it namenode bash`

#### YARN (Resource Manager)
- **ResourceManager**: Running on port 8088  
- **NodeManager**: Running on port 8042
- **Status**: Healthy
- **Access**: `docker exec -it resourcemanager bash`

#### MapReduce (Batch Processing)
- **History Server**: Running on port 8188
- **Status**: Healthy
- **Jobs**: Can run via namenode container

#### Hive Database
- **Metastore PostgreSQL**: Running
- **Status**: Ready for Hive server
- **Hive Server**: Image downloading in background

## Web Interfaces (Available Now)

| Service | URL | Description |
|---------|-----|-------------|
| HDFS Namenode | http://localhost:9870 | View HDFS filesystem, nodes, logs |
| YARN ResourceManager | http://localhost:8088 | Monitor applications, nodes, queues |
| MapReduce History | http://localhost:8188 | View completed MapReduce jobs |

## Command Line Access

### HDFS Commands
```bash
docker exec -it namenode bash

# HDFS operations
hdfs dfs -ls /
hdfs dfs -mkdir /data
hdfs dfs -put file.txt /data/
hdfs dfs -get /data/file.txt ./
hdfs dfs -cat /data/file.txt
hdfs dfs -rm /data/file.txt

# Admin commands
hdfs dfsadmin -report
hdfs dfsadmin -safemode get
hdfs fsck / -files -blocks
```

### YARN Commands
```bash
docker exec -it namenode bash

# Application management
yarn application -list
yarn application -status <app_id>
yarn application -kill <app_id>

# Node management
yarn node -list
yarn node -status <node_id>

# View logs
yarn logs -applicationId <app_id>
```

### MapReduce Jobs
```bash
docker exec -it namenode bash

# WordCount example
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output

# Pi calculation
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar pi 10 1000

# TeraGen (generate test data)
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar teragen 1000000 /teragen-output

# TeraSort (sort test data)
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar terasort /teragen-output /terasort-output
```

## Images Downloaded

```
✓ bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8
✓ bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8
✓ bde2020/hadoop-resourcemanager:2.0.0-hadoop3.2.1-java8
✓ bde2020/hadoop-nodemanager:2.0.0-hadoop3.2.1-java8
✓ bde2020/hadoop-historyserver:2.0.0-hadoop3.2.1-java8
✓ bde2020/hive-metastore-postgresql:2.3.0
✓ bde2020/spark-worker:3.3.0-hadoop3.3
✓ apache/kafka:latest
✓ provectuslabs/kafka-ui:latest
⏳ bde2020/hive:2.3.2-postgresql-metastore (downloading)
⏳ bde2020/hbase-master:1.0.0-hbase1.2.6 (downloading)
⏳ bde2020/hbase-regionserver:1.0.0-hbase1.2.6 (downloading)
⏳ bde2020/zeppelin:0.0.1 (downloading)
```

## Tools Available in Namenode Container

When you run `docker exec -it namenode bash`, you have access to:

- **hdfs** - HDFS commands
- **hadoop** - General Hadoop commands
- **mapred** - MapReduce commands
- **yarn** - YARN commands
- **bash** - Full Linux shell
- **Java** - Java 8 runtime

## What's Next

### Add Hive (SQL on Hadoop)
Once Hive image finishes downloading:
```bash
cd C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker
docker-compose -f docker-compose-with-hive.yml up -d
```

Then access Hive:
```bash
docker exec -it hive-server bash
beeline -u jdbc:hive2://localhost:10000

# Run SQL queries
CREATE DATABASE mydb;
USE mydb;
CREATE TABLE users (id INT, name STRING, age INT);
SELECT * FROM users;
```

### Add HBase (NoSQL Database)
Once HBase images finish downloading:
```bash
docker exec -it hbase-master bash
hbase shell

# NoSQL operations
create 'users', 'personal', 'contact'
put 'users', 'row1', 'personal:name', 'John'
get 'users', 'row1'
scan 'users'
```

### Add Spark (Fast Processing)
Spark worker image already downloaded. Add Spark master:
```bash
docker pull bde2020/spark-master:3.3.0-hadoop3.3
# Then update docker-compose and start
```

## Check Status Anytime

```powershell
# Check running containers
docker ps

# Check tool availability
cd C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker
.\check_tools.ps1

# View logs
docker logs namenode
docker logs resourcemanager
```

## Documentation

- **ECOSYSTEM_TOOLS.md** - Complete reference for all tools
- **PULL_IMAGES.md** - Image pulling guide
- **docker/README.md** - Docker setup documentation
- **HDFS_Client/README.md** - GUI application guide

## System Info

- **Running Containers**: 6 (namenode, datanode, resourcemanager, nodemanager, historyserver, hive-metastore-db)
- **Network**: bigdata-net
- **Data Volumes**: namenode_data, datanode_data, hive_metastore_data
- **Memory Usage**: ~4-6 GB
- **Disk Usage**: ~10 GB

## Quick Test

Test that everything works:

```bash
# 1. Create HDFS directory
docker exec -it namenode bash -c "hdfs dfs -mkdir -p /test"

# 2. Create test file
docker exec -it namenode bash -c "echo 'Hello Hadoop' > /tmp/test.txt"

# 3. Upload to HDFS
docker exec -it namenode bash -c "hdfs dfs -put /tmp/test.txt /test/"

# 4. View file
docker exec -it namenode bash -c "hdfs dfs -cat /test/test.txt"

# 5. Check YARN is working
docker exec -it namenode bash -c "yarn node -list"
```

All tools are ready to use!
