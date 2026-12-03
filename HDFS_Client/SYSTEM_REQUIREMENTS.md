# System Requirements & Setup Guide

Complete guide to run HDFS Client on any laptop.

---

## 📋 Minimum System Requirements

### Hardware Requirements
- **CPU:** 4 cores (minimum), 8 cores recommended
- **RAM:** 8 GB minimum, 16 GB recommended
- **Disk Space:** 20 GB free space minimum
  - 5 GB for Docker images
  - 10 GB for HDFS data storage
  - 5 GB for system operations
- **Network:** Internet connection for initial setup

### Operating System
✅ **Windows 10/11** (64-bit)  
✅ **macOS** (10.15 Catalina or later)  
✅ **Linux** (Ubuntu 20.04+, CentOS 8+, or similar)

---

## 🔧 Required Software

### 1. Docker Desktop
**Version:** Latest stable version

**Download Links:**
- Windows: https://www.docker.com/products/docker-desktop/
- macOS: https://www.docker.com/products/docker-desktop/
- Linux: https://docs.docker.com/engine/install/

**Installation Steps:**

#### Windows:
```powershell
# 1. Download Docker Desktop installer
# 2. Run installer
# 3. Enable WSL 2 (Windows Subsystem for Linux) if prompted
# 4. Restart computer
# 5. Start Docker Desktop
# 6. Verify installation
docker --version
docker-compose --version
```

#### macOS:
```bash
# 1. Download Docker Desktop .dmg
# 2. Drag to Applications folder
# 3. Open Docker Desktop
# 4. Verify installation
docker --version
docker-compose --version
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group (avoid using sudo)
sudo usermod -aG docker $USER
newgrp docker

# Verify
docker --version
docker-compose --version
```

**Docker Settings:**
- **Memory:** Allocate at least 4 GB RAM to Docker
- **CPU:** Allocate at least 2 CPUs
- **Disk:** Allocate at least 20 GB

**Configure in Docker Desktop:**
- Settings → Resources → Advanced
- Adjust Memory, CPUs, and Disk space

---

### 2. Python 3.7+
**Version:** Python 3.7, 3.8, 3.9, 3.10, or 3.11

**Download:** https://www.python.org/downloads/

**Installation Steps:**

#### Windows:
```powershell
# 1. Download Python installer
# 2. Run installer
# ⚠️ IMPORTANT: Check "Add Python to PATH"
# 3. Verify installation
python --version
pip --version
```

#### macOS:
```bash
# Using Homebrew (recommended)
brew install python@3.10

# Or download from python.org
# Verify
python3 --version
pip3 --version
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3 python3-pip

# CentOS/RHEL
sudo yum install python3 python3-pip

# Verify
python3 --version
pip3 --version
```

---

### 3. Git (Optional but Recommended)
**Version:** Latest stable version

**Download:** https://git-scm.com/downloads

**Purpose:** Clone repository from GitHub

**Alternative:** Download ZIP from GitHub if you don't want to install Git

---

## 📦 Project Dependencies

### Python Libraries

Create `requirements.txt`:
```txt
customtkinter==5.2.2
requests==2.31.0
pillow==10.0.0
```

**Installation:**
```bash
pip install -r requirements.txt
```

**Manual Installation:**
```bash
pip install customtkinter==5.2.2
pip install requests==2.31.0
pip install pillow==10.0.0
```

---

## 🐳 Docker Containers Setup

### Required Containers
1. **Hadoop Namenode** - HDFS master node
2. **Hadoop Datanode** - HDFS storage node

### Docker Compose File

Create `docker-compose.yml` in project directory:

```yaml
version: "3"

services:
  namenode:
    image: bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8
    container_name: namenode
    restart: always
    ports:
      - 9870:9870
      - 9000:9000
    volumes:
      - hadoop_namenode:/hadoop/dfs/name
    environment:
      - CLUSTER_NAME=test
    env_file:
      - ./hadoop.env
    networks:
      - bigdata-net

  datanode:
    image: bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8
    container_name: datanode
    restart: always
    ports:
      - 9864:9864
    volumes:
      - hadoop_datanode:/hadoop/dfs/data
    environment:
      SERVICE_PRECONDITION: "namenode:9870"
    env_file:
      - ./hadoop.env
    networks:
      - bigdata-net

volumes:
  hadoop_namenode:
  hadoop_datanode:

networks:
  bigdata-net:
    driver: bridge
```

### Environment File

Create `hadoop.env`:
```env
CORE_CONF_fs_defaultFS=hdfs://namenode:9000
CORE_CONF_hadoop_http_staticuser_user=root
CORE_CONF_hadoop_proxyuser_hue_hosts=*
CORE_CONF_hadoop_proxyuser_hue_groups=*
CORE_CONF_io_compression_codecs=org.apache.hadoop.io.compress.SnappyCodec

HDFS_CONF_dfs_webhdfs_enabled=true
HDFS_CONF_dfs_permissions_enabled=false
HDFS_CONF_dfs_replication=1

YARN_CONF_yarn_log___aggregation___enable=true
YARN_CONF_yarn_log_server_url=http://historyserver:8188/applicationhistory/logs/
YARN_CONF_yarn_resourcemanager_recovery_enabled=true
YARN_CONF_yarn_resourcemanager_store_class=org.apache.hadoop.yarn.server.resourcemanager.recovery.FileSystemRMStateStore
YARN_CONF_yarn_resourcemanager_scheduler_class=org.apache.hadoop.yarn.server.resourcemanager.scheduler.capacity.CapacityScheduler
YARN_CONF_yarn_scheduler_capacity_root_default_maximum___allocation___mb=8192
YARN_CONF_yarn_scheduler_capacity_root_default_maximum___allocation___vcores=4
YARN_CONF_yarn_resourcemanager_fs_state___store_uri=/rmstate
YARN_CONF_yarn_resourcemanager_system___metrics___publisher_enabled=true
YARN_CONF_yarn_resourcemanager_hostname=resourcemanager
YARN_CONF_yarn_resourcemanager_address=resourcemanager:8032
YARN_CONF_yarn_resourcemanager_scheduler_address=resourcemanager:8030
YARN_CONF_yarn_resourcemanager_resource__tracker_address=resourcemanager:8031
YARN_CONF_yarn_timeline___service_enabled=true
YARN_CONF_yarn_timeline___service_generic___application___history_enabled=true
YARN_CONF_yarn_timeline___service_hostname=historyserver
YARN_CONF_mapreduce_map_output_compress=true
YARN_CONF_mapred_map_output_compress_codec=org.apache.hadoop.io.compress.SnappyCodec
YARN_CONF_yarn_nodemanager_resource_memory___mb=16384
YARN_CONF_yarn_nodemanager_resource_cpu___vcores=8
YARN_CONF_yarn_nodemanager_disk___health___checker_max___disk___utilization___per___disk___percentage=98.5
YARN_CONF_yarn_nodemanager_remote___app___log___dir=/app-logs
YARN_CONF_yarn_nodemanager_aux___services=mapreduce_shuffle

MAPRED_CONF_mapreduce_framework_name=yarn
MAPRED_CONF_mapred_child_java_opts=-Xmx4096m
MAPRED_CONF_mapreduce_map_memory_mb=4096
MAPRED_CONF_mapreduce_reduce_memory_mb=8192
MAPRED_CONF_mapreduce_map_java_opts=-Xmx3072m
MAPRED_CONF_mapreduce_reduce_java_opts=-Xmx6144m
```

---

## 📁 Project Structure

Your laptop should have this structure:

```
project-folder/
├── HDFS_Client/
│   ├── main.py
│   ├── file_browser.py
│   ├── hdfs_client.py
│   ├── helpers.py
│   ├── requirements.txt
│   └── README.md
├── docker/
│   ├── docker-compose.yml
│   └── hadoop.env
└── data/  (optional - for local test files)
```

---

## 🚀 Complete Setup Instructions

### Step 1: Install Docker Desktop
1. Download and install Docker Desktop for your OS
2. Start Docker Desktop
3. Wait for Docker to be ready (green indicator)
4. Open terminal/command prompt
5. Verify: `docker --version`

### Step 2: Install Python
1. Download Python 3.7+ for your OS
2. Install (check "Add to PATH" on Windows)
3. Verify: `python --version` or `python3 --version`
4. Verify pip: `pip --version` or `pip3 --version`

### Step 3: Clone/Download Project
```bash
# Option A: Using Git
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker

# Option B: Download ZIP
# 1. Go to GitHub repository
# 2. Click "Code" → "Download ZIP"
# 3. Extract to your desired location
# 4. Open terminal in extracted folder
```

### Step 4: Install Python Dependencies
```bash
# Navigate to project folder
cd HDFS_Client

# Install dependencies
pip install -r requirements.txt

# Or use pip3 on macOS/Linux
pip3 install -r requirements.txt
```

### Step 5: Start Docker Containers
```bash
# Navigate to docker folder
cd ../docker

# Start containers
docker-compose up -d

# Wait 1-2 minutes for containers to start

# Check status (should show "healthy")
docker ps
```

Expected output:
```
CONTAINER ID   IMAGE                                               STATUS
abc123def456   bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8    Up 2 minutes (healthy)
def456abc789   bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8    Up 2 minutes (healthy)
```

### Step 6: Verify HDFS is Running
```bash
# Test connection
docker exec namenode hdfs dfs -ls /

# Check cluster health
docker exec namenode hdfs dfsadmin -report
```

### Step 7: Run HDFS Client
```bash
# Navigate to HDFS_Client folder
cd ../HDFS_Client

# Run application
python main.py

# Or on macOS/Linux
python3 main.py
```

---

## ✅ Verification Checklist

Before running the application, verify:

- [ ] Docker Desktop is running
- [ ] `docker ps` shows namenode and datanode as "healthy"
- [ ] Python 3.7+ is installed
- [ ] All Python dependencies are installed
- [ ] Port 9870 is not used by other applications
- [ ] At least 8 GB RAM available
- [ ] At least 10 GB disk space free

---

## 🐛 Common Issues & Solutions

### Issue 1: Docker Not Starting
**Problem:** Docker Desktop won't start

**Solutions:**
- **Windows:** Enable Virtualization in BIOS, install WSL 2
- **macOS:** Grant Docker permissions in System Preferences
- **Linux:** Start Docker service: `sudo systemctl start docker`

### Issue 2: Port Already in Use
**Problem:** `Error: port 9870 already in use`

**Solution:**
```bash
# Windows
netstat -ano | findstr :9870
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :9870
kill -9 <PID>

# Or change port in docker-compose.yml
ports:
  - 9871:9870  # Use different port
```

### Issue 3: Container Not Healthy
**Problem:** Containers stuck in "starting" state

**Solution:**
```bash
# Check logs
docker logs namenode
docker logs datanode

# Restart containers
docker-compose down
docker-compose up -d

# If still failing, remove volumes and restart
docker-compose down -v
docker-compose up -d
```

### Issue 4: Python Module Not Found
**Problem:** `ModuleNotFoundError: No module named 'customtkinter'`

**Solution:**
```bash
# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall

# Or install individually
pip install customtkinter requests pillow
```

### Issue 5: Permission Denied (Linux)
**Problem:** `Permission denied` when running Docker

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Or run with sudo (not recommended)
sudo docker-compose up -d
```

### Issue 6: Cannot Connect to HDFS
**Problem:** GUI shows "Connection refused"

**Solution:**
1. Wait 2-3 minutes after starting containers
2. Check containers: `docker ps`
3. Verify namenode is healthy
4. Test connection: `docker exec namenode hdfs dfs -ls /`
5. Check if port 9870 is accessible: `curl http://localhost:9870`

---

## 🌐 Network Configuration

### Firewall Settings
Ensure these ports are open:
- **9870** - HDFS NameNode Web UI / WebHDFS API
- **9000** - HDFS NameNode RPC
- **9864** - HDFS DataNode Web UI

### Windows Firewall:
```powershell
# Allow ports
New-NetFirewallRule -DisplayName "HDFS Namenode" -Direction Inbound -LocalPort 9870 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "HDFS Datanode" -Direction Inbound -LocalPort 9864 -Protocol TCP -Action Allow
```

### Linux Firewall (ufw):
```bash
sudo ufw allow 9870/tcp
sudo ufw allow 9864/tcp
sudo ufw reload
```

---

## 📝 Quick Start Command Summary

```bash
# 1. Install Docker and Python (one-time setup)

# 2. Clone project
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker

# 3. Install Python dependencies
cd HDFS_Client
pip install -r requirements.txt

# 4. Start Docker containers
cd ../docker
docker-compose up -d

# 5. Wait 2 minutes, then verify
docker ps

# 6. Run application
cd ../HDFS_Client
python main.py
```

---

## 💻 Platform-Specific Notes

### Windows
- **Enable WSL 2** for Docker Desktop
- Use **PowerShell** or **Command Prompt** (not Git Bash for Docker commands)
- **Python command:** `python` (not `python3`)
- **Path separator:** Use backslashes `\` or forward slashes `/`

### macOS
- **Docker Desktop** requires macOS 10.15+
- **Python command:** `python3` (system python is 2.7)
- **Pip command:** `pip3`
- Grant Docker **Full Disk Access** in Security & Privacy settings

### Linux
- **No Docker Desktop** - use Docker Engine directly
- Add user to **docker group** to avoid sudo
- **Python command:** `python3`
- **Pip command:** `pip3`

---

## 📊 Resource Monitoring

### Check Docker Resource Usage
```bash
# Container stats
docker stats

# Disk usage
docker system df

# Clean up unused resources
docker system prune -a
```

### Expected Resource Usage
- **CPU:** 20-30% idle, 60-80% during MapReduce
- **RAM:** 2-4 GB for containers
- **Disk:** 5-10 GB for Hadoop data

---

## 🔄 Starting/Stopping

### Daily Usage
```bash
# Start
cd docker
docker-compose start

# Run application
cd ../HDFS_Client
python main.py

# Stop (when done)
docker-compose stop
```

### Complete Shutdown
```bash
# Stop and remove containers (keeps data)
docker-compose down

# Stop and remove everything (deletes data)
docker-compose down -v
```

---

## 📞 Support

If you encounter issues not covered here:

1. Check [GitHub Issues](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/issues)
2. Review Docker logs: `docker logs namenode`
3. Verify system meets minimum requirements
4. Try clean restart: `docker-compose down -v && docker-compose up -d`

---

**Last Updated:** December 2026  
**Compatible With:** HDFS Client v2.0.0+
