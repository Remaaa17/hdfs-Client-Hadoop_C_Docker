# HDFS Client

Modern GUI application for managing Hadoop Distributed File System with integrated Docker terminal.

## Features

- Browse HDFS files with modern graphical interface
- Upload and download files between local system and HDFS
- Create, delete, and rename folders
- Integrated Docker terminal for executing Hadoop commands
- Command history with UP/DOWN arrow navigation
- Light and dark theme support
- Real-time error messages from Docker container
- Run MapReduce jobs directly from terminal

## Requirements

### Software
- Python 3.7 or higher
- Docker Desktop
- 8 GB RAM minimum
- 20 GB disk space

### Python Libraries (Auto-Installed)

When you run `pip install -r requirements.txt`, these libraries are automatically downloaded:

1. **customtkinter (5.2.2)** - Modern GUI framework (~2 MB)
2. **requests (2.31.0)** - HTTP client for HDFS API (~500 KB)
3. **pillow (10.0.0)** - Image processing (~3 MB)

Total download size: ~6 MB
Installation: Automatic via pip
No manual downloads needed

## Who This Tool Is For

**Suitable For:**
- Data Engineers managing HDFS files
- Big Data Students learning Hadoop
- Data Scientists accessing datasets
- Developers testing Hadoop applications
- Researchers processing large datasets
- Anyone learning distributed file systems

**Skill Levels:**
- Beginners: Use GUI, no command line needed
- Intermediate: Use terminal for HDFS commands
- Advanced: Run MapReduce jobs, customize settings

**Use Cases:**
- Educational: University courses, training, self-study
- Development: Local Hadoop development and testing
- Research: Data analysis and processing
- Prototyping: Test ideas before production deployment

**Not For:**
- Production enterprise clusters (use Ambari/Cloudera Manager)
- Users without 8 GB RAM or Docker support

For more details, see INSTALLATION_NOTES.md

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker
```

2. Install Python dependencies:
```bash
cd HDFS_Client
pip install -r requirements.txt
```

3. Start Docker containers:
```bash
cd ../docker
docker-compose up -d
```

4. Wait 2 minutes for containers to start, then verify:
```bash
docker ps
```

5. Run the application:
```bash
cd ../HDFS_Client
python main.py
```

## Project Structure

```
hdfs-Client-Hadoop_C_Docker/
├── HDFS_Client/              Main application
│   ├── main.py              Entry point
│   ├── file_browser.py      GUI and terminal logic
│   ├── hdfs_client.py       HDFS WebHDFS API client
│   ├── helpers.py           Utility functions
│   └── requirements.txt     Python dependencies
│
└── docker/                   Docker configuration
    ├── docker-compose.yml   Container setup
    └── hadoop.env           Hadoop settings
```

## Usage

### Starting the Application

```bash
cd HDFS_Client
python main.py
```

The GUI will open and connect to localhost:9870.

### GUI Operations

- **New Folder**: Create directory in HDFS
- **Upload**: Upload file from local to HDFS
- **Download**: Download selected file to local
- **Delete**: Remove selected file or folder
- **Refresh**: Reload current directory
- **Terminal**: Open integrated Docker terminal
- **Theme**: Toggle between light and dark mode

### Terminal Commands

Click the Terminal button to open the integrated terminal. You can execute any bash or Hadoop command:

**HDFS Commands:**
```bash
hdfs dfs -ls /
hdfs dfs -mkdir /newfolder
hdfs dfs -put /tmp/file.txt /
hdfs dfs -get /file.txt /tmp/
hdfs dfs -cat /file.txt
hdfs dfs -rm -r /folder
hdfs dfs -du -h /
```

**MapReduce:**
```bash
hadoop jar /opt/hadoop-3.2.1/share/hadoop/mapreduce/hadoop-mapreduce-examples-3.2.1.jar wordcount /input /output
```

**Cluster Status:**
```bash
jps
hdfs dfsadmin -report
yarn application -list
```

**Terminal Features:**
- Press UP/DOWN arrows to navigate command history
- Type `help` to see all available commands
- Type `clear` to clear the screen
- Type `exit` to close terminal

## Configuration

Edit `main.py` to change connection settings:

```python
HDFS_HOST = "localhost"
HDFS_PORT = 9870
HDFS_USER = "root"
```

## Troubleshooting

**Cannot connect to HDFS:**
- Check Docker containers are running: `docker ps`
- Both namenode and datanode should show as "healthy"
- Wait 2-3 minutes after starting containers

**Port already in use:**
- Check what is using port 9870
- Change port in docker-compose.yml if needed

**Container not healthy:**
- Check logs: `docker logs namenode`
- Restart containers: `docker-compose restart`

**Python module not found:**
```bash
pip install -r requirements.txt --force-reinstall
```

## Docker Management

**Start containers:**
```bash
cd docker
docker-compose up -d
```

**Stop containers:**
```bash
docker-compose stop
```

**Restart containers:**
```bash
docker-compose restart
```

**Remove containers (keeps data):**
```bash
docker-compose down
```

**Remove everything including data:**
```bash
docker-compose down -v
```

## System Requirements

**Minimum:**
- CPU: 4 cores
- RAM: 8 GB
- Disk: 20 GB free
- OS: Windows 10/11, macOS 10.15+, Linux

**Recommended:**
- CPU: 8 cores
- RAM: 16 GB
- Disk: 50 GB free
- SSD storage

## Documentation

- README.md - This file
- QUICK_START.md - 5-minute setup guide
- SYSTEM_REQUIREMENTS.md - Detailed requirements
- CHANGELOG.md - Version history

## Technologies

- Python 3.7+
- CustomTkinter - Modern GUI framework
- Docker - Container platform
- Hadoop 3.2.1 - Distributed file system
- WebHDFS REST API - HDFS communication

## License

MIT License

## Contributing

Contributions welcome. Please submit a Pull Request.

## Version

Current version: 2.0.0

**Changes in v2.0.0:**
- Real Docker terminal integration
- Command history with arrow keys
- Light/dark theme support
- Full Hadoop ecosystem commands
- Improved error handling
- Updated documentation

## Support

For issues and questions:
- Check SYSTEM_REQUIREMENTS.md for setup help
- Review troubleshooting section above
- Check GitHub Issues

## Notes

- This application requires Docker containers to be running
- Commands are executed directly in the Docker namenode container
- The terminal supports any bash command, not just HDFS
- Files are managed through WebHDFS REST API on port 9870
