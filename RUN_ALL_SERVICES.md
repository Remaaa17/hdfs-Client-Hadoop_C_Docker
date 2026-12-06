# Run All Big Data Services

Quick commands to manage all services (HDFS, YARN, HBase, ZooKeeper).

## Start All Services

```powershell
cd "C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker"
.\start-all-services.ps1
```

This starts:
- **HDFS**: NameNode + DataNode
- **YARN**: ResourceManager + NodeManager + HistoryServer
- **HBase**: Master + RegionServer
- **ZooKeeper**: Embedded in HBase Master

## Check Service Status

```powershell
.\check-all-services.ps1
```

Shows all running containers and their JPS processes.

## Stop All Services

```powershell
.\stop-all-services.ps1
```

Stops all containers.

## Expected JPS Processes

After running `start-all-services.ps1`, you should see:

| Container | JPS Process |
|-----------|-------------|
| namenode | NameNode |
| datanode | DataNode |
| resourcemanager | ResourceManager |
| nodemanager | NodeManager |
| historyserver | ApplicationHistoryServer |
| hbase-master | HMaster + Main (ZooKeeper) |
| hbase-regionserver | HRegionServer |

## Web Interfaces

- **HDFS NameNode**: http://localhost:9870
- **YARN ResourceManager**: http://localhost:8088
- **MapReduce History**: http://localhost:8188
- **HBase Master**: http://localhost:16010

## Command Line Access

### HDFS
```bash
docker exec -it namenode bash
hdfs dfs -ls /
```

### YARN
```bash
docker exec -it resourcemanager bash
yarn application -list
```

### HBase
```bash
docker exec -it hbase-master bash
hbase shell
# Inside HBase shell:
status
list
quit
```

### ZooKeeper
ZooKeeper is embedded in HBase Master. Check it's running:
```bash
docker exec hbase-master jps
# Should show: Main (ZooKeeper) and HMaster
```

## Troubleshooting

### Containers not starting
```powershell
# Check logs
docker logs namenode
docker logs resourcemanager
docker logs hbase-master

# Restart specific container
docker restart namenode
```

### HBase RegionServer keeps restarting
This is normal during initialization. Wait 1-2 minutes and check again:
```powershell
docker ps
```

### Port conflicts
Make sure these ports are available:
- 9000, 9870, 9864 (HDFS)
- 8088, 8042, 8188 (YARN)
- 16010, 16030 (HBase)

## Quick Test

Test that everything works:

```bash
# HDFS test
docker exec namenode bash -c "hdfs dfs -mkdir -p /test && hdfs dfs -ls /"

# YARN test
docker exec resourcemanager bash -c "yarn node -list"

# HBase test
docker exec hbase-master bash -c "echo 'status' | hbase shell"
```

## Manual Start (Alternative)

If the script doesn't work, manually start services:

```powershell
cd "C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker"

# Start HDFS
docker-compose up -d namenode datanode

# Start YARN
docker-compose up -d resourcemanager nodemanager historyserver

# Start HBase
docker-compose up -d hbase-master hbase-regionserver

# Check status
docker ps
```

## Notes

- ZooKeeper runs inside the HBase Master container (shown as "Main" in JPS)
- All services share the same Docker network: `bigdata-net`
- Data persists in Docker volumes even after stopping containers
- First startup may take 2-3 minutes for all services to become healthy
