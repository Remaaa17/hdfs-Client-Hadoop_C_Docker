# Docker Hadoop Ecosystem

Complete Docker setup for Hadoop Big Data ecosystem with all required tools.

## Quick Start

### Option 1: Minimal Setup (HDFS only)
```powershell
docker-compose up -d
```
**Containers:** namenode, datanode (2 containers)

### Option 2: Full Big Data Stack
```powershell
docker-compose -f docker-compose-full.yml up -d
```
**Containers:** 19 containers with HDFS, YARN, Hive, HBase, Spark, Kafka, Zeppelin, Jupyter, Airflow

## Files

- `docker-compose.yml` - Minimal setup (HDFS, Spark, Kafka, Airflow, Jupyter)
- `docker-compose-full.yml` - Full ecosystem (adds YARN, Hive, HBase, Zeppelin)
- `pull_all_images.ps1` - Pull all required Docker images
- `check_tools.ps1` - Check what containers/tools are running
- `PULL_IMAGES.md` - Detailed pull instructions
- `ECOSYSTEM_TOOLS.md` - Complete tool reference guide
- `DOCKER_COMMANDS.txt` - Quick command reference

## Pull All Images First

Before starting containers, pull all required images:

```powershell
.\pull_all_images.ps1
```

This will download all images from Docker Hub (~10 GB total).

## Check Status

```powershell
.\check_tools.ps1
```

Shows:
- Which containers are running
- Available tools and ports
- Quick access commands
- Web interface URLs

## Available Tools

### Core Hadoop
- **HDFS** - Distributed file system
- **YARN** - Resource manager
- **MapReduce** - Batch processing

### SQL & NoSQL
- **Hive** - SQL on Hadoop
- **HBase** - Column-oriented NoSQL database

### Processing Engines
- **Spark** - Fast distributed processing
- **MapReduce** - Traditional batch processing

### Streaming
- **Kafka** - Message broker and streaming platform

### Notebooks & Interactive
- **Zeppelin** - Web-based notebook with Spark integration
- **Jupyter Lab** - Python notebook with PySpark

### Orchestration
- **Airflow** - Workflow scheduler and orchestrator

## Web Interfaces

After starting containers:

| Service | URL | Credentials |
|---------|-----|-------------|
| HDFS Namenode | http://localhost:9870 | - |
| YARN ResourceManager | http://localhost:8088 | - |
| MapReduce History | http://localhost:8188 | - |
| Spark Master | http://localhost:8080 | - |
| Spark Worker | http://localhost:8081 | - |
| Zeppelin | http://localhost:8082 | - |
| Jupyter Lab | http://localhost:8888 | token: lab |
| Kafka UI | http://localhost:8090 | - |
| Airflow | http://localhost:8083 | admin/admin |
| Hive Server | http://localhost:10002 | - |
| HBase Master | http://localhost:16010 | - |

## Command Line Access

### HDFS
```powershell
docker exec -it namenode bash
hdfs dfs -ls /
```

### Hive
```powershell
docker exec -it hive-server bash
beeline -u jdbc:hive2://localhost:10000
```

### HBase
```powershell
docker exec -it hbase-master bash
hbase shell
```

### Spark
```powershell
docker exec -it spark-master bash
spark-shell
pyspark
```

### Kafka
```powershell
docker exec -it kafka bash
kafka-topics.sh --list --bootstrap-server localhost:9092
```

## Configuration Files

### hadoop/hadoop.env
Environment variables for all Hadoop containers:
- Hadoop version
- Core, HDFS, YARN, MapReduce settings
- Memory configurations

### .env
Port mappings and image versions:
- Hadoop: 2.0.0-hadoop3.2.1-java8
- Spark: 3.3.0-hadoop3.3
- Kafka: latest
- Airflow: 2.8.0-python3.11

## System Requirements

### Minimal Setup
- **RAM:** 4 GB minimum, 8 GB recommended
- **Disk:** 10 GB free space
- **CPU:** 2 cores minimum
- **Containers:** 2 (namenode, datanode)

### Full Stack
- **RAM:** 16 GB minimum, 32 GB recommended
- **Disk:** 50 GB free space
- **CPU:** 4+ cores recommended
- **Containers:** 19

## Common Commands

### Start containers
```powershell
docker-compose up -d                           # Minimal
docker-compose -f docker-compose-full.yml up -d   # Full
```

### Stop containers
```powershell
docker-compose down
docker-compose -f docker-compose-full.yml down
```

### View logs
```powershell
docker logs namenode
docker logs -f spark-master
```

### Check status
```powershell
docker ps
.\check_tools.ps1
```

### Restart containers
```powershell
docker-compose restart
docker restart namenode
```

### Remove all data (WARNING: destroys all data)
```powershell
docker-compose down -v
docker volume prune
```

## Troubleshooting

### Containers not starting
```powershell
# Check logs
docker logs namenode
docker logs datanode

# Restart Docker Desktop
# Then restart containers
docker-compose restart
```

### Out of memory
```powershell
# Edit docker-compose.yml
# Reduce worker memory:
SPARK_WORKER_MEMORY=2G  # Instead of 3G

# Or close other applications
# Increase Docker Desktop memory limit in Settings
```

### Port already in use
```powershell
# Check what's using the port
netstat -ano | findstr :9870

# Change port in .env file
NAMENODE_UI_PORT=9871  # Instead of 9870

# Then restart
docker-compose down
docker-compose up -d
```

### HDFS in safe mode
```powershell
docker exec -it namenode bash
hdfs dfsadmin -safemode leave
```

### Cannot connect to Hive
```powershell
# Wait for metastore to initialize (1-2 minutes)
docker logs hive-metastore

# Check if metastore is ready
docker exec -it hive-server bash
beeline -u jdbc:hive2://localhost:10000
```

## Data Persistence

All data is stored in Docker volumes:
- `namenode_data` - HDFS namenode metadata
- `datanode_data` - HDFS actual data
- `postgres_data` - Airflow database
- `kafka_data` - Kafka messages
- `hive_metastore_data` - Hive table metadata

Data persists across container restarts but is deleted with `docker-compose down -v`.

## Network

All containers are on the `bigdata-net` network and can communicate:
- By container name: `hdfs://namenode:9000`
- By hostname: `spark://spark-master:7077`
- By service name: `jdbc:hive2://hive-server:10000`

## Examples

See [ECOSYSTEM_TOOLS.md](ECOSYSTEM_TOOLS.md) for detailed examples of:
- HDFS commands
- MapReduce jobs
- Hive queries
- HBase operations
- Spark applications
- Kafka producers/consumers
- Integration workflows

## Documentation

- [PULL_IMAGES.md](PULL_IMAGES.md) - Image pulling guide
- [ECOSYSTEM_TOOLS.md](ECOSYSTEM_TOOLS.md) - Complete tool reference
- [DOCKER_COMMANDS.txt](DOCKER_COMMANDS.txt) - Quick command cheatsheet

## Support

For issues:
1. Check logs: `docker logs <container_name>`
2. Restart container: `docker restart <container_name>`
3. Check status: `.\check_tools.ps1`
4. Review documentation in ECOSYSTEM_TOOLS.md
