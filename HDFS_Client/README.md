# HDFS Client

Modern GUI application for managing Hadoop Distributed File System (HDFS) with integrated Docker terminal.

## Features

### 🎨 Modern GUI Interface
- **File Browser** - Navigate HDFS directories with intuitive GUI
- **File Operations** - Upload, download, delete, rename files and folders
- **Real-time Status** - Live connection status and file system statistics
- **Dark/Light Mode** - Toggle between themes for comfortable viewing
- **Search & Filter** - Quick search through files and directories
- **Drag & Drop** - Easy file management interface

### 💻 Integrated Docker Terminal
- **Real Bash Terminal** - Execute any command directly in Docker namenode container
- **Full Hadoop Ecosystem Support** - HDFS, YARN, MapReduce commands
- **Command History** - Use UP/DOWN arrows to navigate previous commands
- **Real Error Messages** - See actual bash/Hadoop errors for debugging
- **Pipes & Redirects** - Full bash functionality with pipes and output redirection

### 📁 HDFS Operations
- List files and directories with detailed information
- Create, delete, rename folders
- Upload files from local system to HDFS
- Download files from HDFS to local system
- View file content directly in GUI
- Manage file permissions and ownership

### 🗺️ MapReduce Support
- Run MapReduce jobs directly from terminal
- Built-in examples (WordCount, Pi calculation, TeraSort)
- View job status and logs
- Process and analyze large datasets

## Requirements

### Quick Requirements
- **Python 3.7+** - Application runtime
- **Docker Desktop** - Container platform
- **8 GB RAM** minimum - Hardware requirement
- **20 GB Disk Space** - Storage for containers and data

📖 **For detailed requirements, see:**
- 🚀 [QUICK_START.md](QUICK_START.md) - Get running in 5 minutes
- 📋 [SYSTEM_REQUIREMENTS.md](SYSTEM_REQUIREMENTS.md) - Complete setup guide for any laptop
- 📝 [SETUP_SUMMARY.txt](SETUP_SUMMARY.txt) - Quick reference summary

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Start Docker containers:
```bash
cd ../docker
docker-compose up -d
```

4. Wait for containers to be healthy:
```bash
docker ps
```

## Usage

### Starting the Application

```bash
python main.py
```

The application will connect to `localhost:9870` (Docker namenode).

### GUI Features

**Navigation:**
- **Home** - Go to root directory (/)
- **Back/Forward** - Navigate through browsing history
- **Up** - Go to parent directory
- **Refresh** - Reload current directory

**File Operations:**
- **New Folder** - Create new directory in HDFS
- **Upload** - Upload file from local system
- **Download** - Download selected file to local system
- **Delete** - Remove selected file/folder
- **Rename** - Rename selected item

**Theme:**
- Click **Theme** button to toggle between dark and light modes

### Terminal Commands

Click **Terminal** button to open the integrated Docker terminal.

#### HDFS Commands
```bash
# List files
hdfs dfs -ls /
hdfs dfs -ls -R /                        # Recursive
hdfs dfs -ls -h /                        # Human-readable sizes

# File operations
hdfs dfs -put localfile.txt /            # Upload
hdfs dfs -get /file.txt ./               # Download
hdfs dfs -cat /file.txt                  # View content
hdfs dfs -mkdir /newfolder               # Create directory
hdfs dfs -rm /file.txt                   # Delete file
hdfs dfs -rm -r /folder                  # Delete folder
hdfs dfs -mv /old /new                   # Move/rename
hdfs dfs -cp /src /dst                   # Copy

# Disk usage
hdfs dfs -du -h /                        # Disk usage
hdfs dfs -df -h /                        # Filesystem capacity

# Permissions
hdfs dfs -chmod 755 /file                # Change permissions
hdfs dfs -chown user:group /file         # Change owner
```

#### MapReduce Commands
```bash
# Run WordCount example
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output

# View results sorted by frequency
hdfs dfs -cat /output/part-r-00000 | sort -k2 -nr | head -20

# Calculate Pi
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar pi 10 1000
```

#### YARN Commands
```bash
yarn application -list                   # List applications
yarn application -status <app_id>        # Application status
yarn node -list                          # List cluster nodes
yarn logs -applicationId <app_id>        # View logs
```

#### Cluster Management
```bash
jps                                      # Java processes
hdfs dfsadmin -report                    # Cluster health
hdfs fsck /                              # Filesystem check
hdfs dfsadmin -safemode get              # Safe mode status
```

#### Terminal Features
- **UP/DOWN Arrows** - Navigate command history
- **TAB** - Auto-complete (bash standard)
- **Pipes** - `hdfs dfs -cat /file | grep "pattern"`
- **Redirects** - `hdfs dfs -ls / > /tmp/list.txt`
- Type `help` - Show all available commands
- Type `clear` - Clear terminal screen
- Type `exit` - Close terminal

## Docker Setup

Your Docker environment includes:
- **Namenode** - HDFS master node (port 9870)
- **Datanode** - HDFS storage node (port 9864)
- **Hadoop 3.2.1** - With HDFS, YARN, MapReduce

### Docker Commands (PowerShell)

```powershell
# Start containers
docker-compose up -d

# Stop containers
docker-compose down

# Check status
docker ps

# View logs
docker logs namenode
docker logs datanode

# Restart containers
docker-compose restart
```

## Configuration

The application connects to HDFS using WebHDFS REST API:

**Default Settings:**
- Host: `localhost`
- Port: `9870`
- User: `root`

To change connection settings, edit `main.py`:

```python
HDFS_HOST = "localhost"
HDFS_PORT = 9870
HDFS_USER = "root"
```

## Project Structure

```
HDFS_Client/
├── main.py                 # Application entry point
├── file_browser.py         # Main GUI and terminal logic
├── hdfs_client.py          # HDFS WebHDFS API client
├── helpers.py              # Helper functions
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Examples

### Upload and Process Text File

1. **Upload file via GUI:**
   - Click **Upload** button
   - Select `shakespeare.txt`
   - File uploaded to HDFS

2. **Run MapReduce WordCount:**
   - Click **Terminal** button
   - Run command:
   ```bash
   hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /shakespeare.txt /output
   ```

3. **View Results:**
   ```bash
   hdfs dfs -cat /output/part-r-00000 | sort -k2 -nr | head -50
   ```

### Create Folder Structure

```bash
# In terminal
hdfs dfs -mkdir -p /project/data/input
hdfs dfs -mkdir -p /project/data/output
hdfs dfs -ls -R /project
```

### Download MapReduce Results

1. In terminal:
```bash
hdfs dfs -get /output/part-r-00000 /tmp/results.txt
```

2. In PowerShell:
```powershell
docker cp namenode:/tmp/results.txt ./results.txt
```

## Troubleshooting

### Cannot Connect to HDFS
- **Solution:** Check Docker containers are running
  ```bash
  docker ps
  ```
- If not running: `docker-compose up -d`

### "Connection refused" Error
- **Solution:** Wait for containers to be healthy
  ```bash
  docker ps  # Check STATUS shows "healthy"
  ```

### Commands Not Found in Terminal
- **Solution:** You're in the Docker container, Hadoop commands are pre-installed
  ```bash
  jps  # Should show NameNode process
  ```

### Safe Mode Errors
- **Solution:** Leave safe mode
  ```bash
  hdfs dfsadmin -safemode leave
  ```

### Upload/Download Fails
- **Solution:** Check HDFS has space and datanode is running
  ```bash
  hdfs dfs -df -h
  hdfs dfsadmin -report
  ```

## Technologies Used

- **Python 3.x** - Core application
- **CustomTkinter** - Modern GUI framework
- **Docker** - Container platform
- **Hadoop 3.2.1** - Distributed storage and processing
- **WebHDFS REST API** - HDFS communication
- **Requests** - HTTP client library

## Screenshots

### Main GUI
![HDFS Client Interface](https://via.placeholder.com/800x500?text=HDFS+Client+GUI)

### Integrated Terminal
![Docker Terminal](https://via.placeholder.com/800x400?text=Integrated+Terminal)

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

Developed for Big Data processing and HDFS management

## Acknowledgments

- Apache Hadoop project
- bde2020 for Docker Hadoop images
- CustomTkinter framework

## Version History

### v2.0.0 (Latest)
- ✨ Real Docker terminal integration
- ✨ Command history with UP/DOWN arrows
- ✨ Full Hadoop ecosystem support
- ✨ Light/Dark theme toggle
- ✨ Improved error handling
- 🐛 Fixed file download functionality
- 🐛 Fixed light mode text visibility

### v1.0.0
- Initial release
- Basic HDFS file browser
- Upload/download functionality
- Simple terminal commands

---

**Note:** This application requires Docker containers to be running. Make sure to start the namenode and datanode containers before using the GUI or terminal features.
