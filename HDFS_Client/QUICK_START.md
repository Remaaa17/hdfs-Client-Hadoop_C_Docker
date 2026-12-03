# Quick Start Guide - HDFS Client

**Get up and running in 5 minutes!**

---

## ⚡ What You Need

### Must Have (3 things):
1. **Docker Desktop** - Download: https://www.docker.com/products/docker-desktop/
2. **Python 3.7+** - Download: https://www.python.org/downloads/
3. **8 GB RAM** minimum on your laptop

### Nice to Have:
- Git (optional) - Download: https://git-scm.com/downloads/
- 10+ GB free disk space

---

## 🚀 Setup (5 Steps)

### Step 1: Install Docker Desktop ⏱️ 5 min
```
1. Download Docker Desktop for your OS
2. Install it
3. Start Docker Desktop
4. Wait for green "Docker is running" icon
```

**Verify:**
```bash
docker --version
```
Should show: `Docker version 20.x.x` or higher

---

### Step 2: Install Python ⏱️ 3 min
```
1. Download Python 3.7 or newer
2. Install (⚠️ Check "Add Python to PATH" on Windows)
3. Restart terminal/command prompt
```

**Verify:**
```bash
python --version
```
Should show: `Python 3.x.x`

---

### Step 3: Get the Project ⏱️ 2 min

**Option A - With Git:**
```bash
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker
```

**Option B - Without Git:**
```
1. Go to: https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker
2. Click green "Code" button
3. Click "Download ZIP"
4. Extract ZIP file
5. Open terminal in extracted folder
```

---

### Step 4: Install Python Libraries ⏱️ 2 min
```bash
cd HDFS_Client
pip install -r requirements.txt
```

**On macOS/Linux, use:**
```bash
pip3 install -r requirements.txt
```

---

### Step 5: Start Everything ⏱️ 3 min

**Start Docker containers:**
```bash
# From project folder
cd docker
docker-compose up -d
```

**Wait 2 minutes, then check:**
```bash
docker ps
```

You should see:
```
CONTAINER ID   IMAGE                           STATUS
xxxxx          hadoop-namenode:...             Up 2 minutes (healthy)
xxxxx          hadoop-datanode:...             Up 2 minutes (healthy)
```

**Run the application:**
```bash
cd ../HDFS_Client
python main.py
```

🎉 **Done! The GUI should open!**

---

## ✅ Quick Test

1. GUI opens? ✓
2. Click **Terminal** button
3. Type: `hdfs dfs -ls /`
4. See output? ✓

**Working!** 🚀

---

## 🛑 If Something Goes Wrong

### Docker not running?
```bash
# Windows: Open Docker Desktop application
# macOS: Open Docker Desktop from Applications
# Linux: sudo systemctl start docker
```

### Python not found?
```bash
# Try python3 instead of python
python3 main.py

# Or check if installed
which python
which python3
```

### Port already in use?
```bash
# Check what's using port 9870
# Windows:
netstat -ano | findstr :9870

# macOS/Linux:
lsof -i :9870

# Kill the process or change port in docker-compose.yml
```

### Containers not healthy?
```bash
# Wait 3 more minutes
# Then check logs:
docker logs namenode
docker logs datanode

# Restart if needed:
docker-compose down
docker-compose up -d
```

---

## 📁 Project Structure Needed

```
your-laptop/
└── project-folder/
    ├── HDFS_Client/          ← Python application
    │   ├── main.py
    │   ├── file_browser.py
    │   └── requirements.txt
    └── docker/               ← Docker config
        ├── docker-compose.yml
        └── hadoop.env
```

---

## 💡 Daily Usage

**Start working:**
```bash
# 1. Make sure Docker Desktop is running
# 2. Start containers (if stopped)
cd docker
docker-compose start

# 3. Run application
cd ../HDFS_Client
python main.py
```

**Stop working:**
```bash
# Stop containers (keeps your data)
cd docker
docker-compose stop
```

---

## 🎯 Next Steps

Once running, try:

1. **Upload a file:**
   - Click "Upload" button
   - Select any .txt file
   - See it in HDFS!

2. **Use Terminal:**
   - Click "Terminal" button
   - Type: `hdfs dfs -ls /`
   - Type: `help` - see all commands

3. **Run WordCount:**
   ```bash
   # In terminal:
   hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /yourfile.txt /output
   ```

---

## 📞 Need Help?

- **Full Documentation:** See `SYSTEM_REQUIREMENTS.md`
- **Commands Reference:** Type `help` in terminal
- **GitHub Issues:** https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/issues

---

## ✨ Feature Highlights

- 📂 Browse HDFS files with modern GUI
- 💻 Real Docker terminal (any bash command!)
- ⬆️ Command history (UP/DOWN arrows)
- 🎨 Dark/Light themes
- 🗺️ Run MapReduce jobs
- 📊 Monitor cluster health

---

**Time to productive:** ~15 minutes  
**Difficulty:** Beginner-friendly  
**Support:** Community-driven

Enjoy your HDFS Client! 🎉
