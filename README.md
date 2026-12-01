# HDFS File Browser

A modern, professional GUI application for managing Hadoop Distributed File System (HDFS) with an integrated terminal.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-brightgreen.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

### Modern GUI Interface
- **Professional Design**: Dark theme with navy/blue color scheme
- **Intuitive Navigation**: Back, Forward, Up, Home buttons with history
- **Real-time Search**: Filter files and folders instantly
- **Sortable Columns**: Click headers to sort by name, size, date, etc.
- **Context Menu**: Right-click for quick actions
- **Responsive Layout**: Resizable window with adaptive components

### File Operations
- 📁 Create, delete, and rename folders
- 📄 Upload and download files
- 🔍 Browse HDFS directory structure
- 📊 View file properties (size, owner, permissions, timestamps)
- 🎯 Drag-and-drop support (via dialogs)

### Integrated Terminal
- **Full HDFS Command Support**:
  - `ls` - List directory contents
  - `cd` - Change directory
  - `mkdir` - Create directories
  - `rm` - Delete files/folders
  - `cat` - View file contents
  - `put` - Upload files
  - `get` - Download files
  - `mv` - Rename/move files
  - `du` - Disk usage
  - `stat` - File statistics
  
- **Smart Error Handling**: Intelligent recommendations for fixing errors
- **Color-coded Output**: Success (green), errors (red), warnings (orange)
- **Command History**: Navigate previous commands
- **GUI Synchronization**: Terminal actions update the GUI automatically

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Docker and Docker Compose
- Windows/Linux/macOS

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/hdfs-file-browser.git
cd hdfs-file-browser
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Start HDFS containers**
```bash
cd docker
docker-compose up -d namenode datanode
```

Wait 60 seconds for HDFS to initialize.

4. **Run the application**
```bash
cd ../HDFS_Client
python main.py
```

## 📁 Project Structure

```
hdfs-file-browser/
├── HDFS_Client/              # Main application
│   ├── main.py              # Entry point
│   ├── file_browser.py      # GUI implementation
│   ├── hdfs_client.py       # HDFS WebHDFS client
│   ├── helpers.py           # Utility functions
│   └── hdfs_gui_client_BACKUP.py
│
├── docker/                   # Docker configuration
│   ├── docker-compose.yml   # HDFS containers setup
│   ├── .env                 # Environment variables
│   ├── airflow/             # Apache Airflow
│   ├── hadoop/              # Hadoop configuration
│   ├── jupyter/             # Jupyter notebook
│   └── spark/               # Apache Spark
│
├── scripts/                  # Utility scripts
│   ├── start_hdfs.bat       # Windows: Start HDFS
│   └── run_gui.bat          # Windows: Run GUI
│
├── requirements.txt          # Python dependencies
├── README.md                # This file
└── .gitignore               # Git ignore rules
```

## 🛠️ Configuration

### HDFS Connection

Edit `HDFS_Client/main.py` to configure connection:

```python
HDFS_HOST = "localhost"  # HDFS namenode host
HDFS_PORT = 9870         # WebHDFS port
HDFS_USER = "root"       # HDFS user
```

### Docker Ports

Default ports (can be changed in `docker/docker-compose.yml`):
- **9870**: HDFS NameNode Web UI
- **9000**: HDFS NameNode RPC
- **9864**: HDFS DataNode

## 📸 Screenshots

### Main Interface
Modern file browser with sortable columns, search, and navigation toolbar.

### Terminal
Integrated HDFS terminal with command history and smart error handling.

### File Operations
Upload, download, delete, and manage HDFS files with confirmation dialogs.

## 🔧 Troubleshooting

### HDFS Connection Error
```
Error: 404 Not Found
Solution: Ensure HDFS containers are running
  docker ps
  cd docker && docker-compose up -d
```

### DataNode Not Healthy
Wait 60 seconds after starting containers for DataNode to initialize.

### Upload Fails
Check that DataNode is healthy:
```bash
docker exec namenode hdfs dfsadmin -report
```

## 📚 Usage Examples

### Terminal Commands

**List files:**
```bash
hdfs> ls /
hdfs> ls /user
```

**Create folder:**
```bash
hdfs> mkdir /data
hdfs> mkdir test_folder
```

**Upload file:**
```bash
hdfs> put C:\temp\file.txt /file.txt
```

**Download file:**
```bash
hdfs> get /file.txt
hdfs> get /file.txt C:\downloads\file.txt
```

**Delete:**
```bash
hdfs> rm /file.txt
hdfs> rm -r /folder
```

**View file:**
```bash
hdfs> cat /file.txt
```

**File info:**
```bash
hdfs> stat /file.txt
hdfs> du /folder
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **CustomTkinter**: Modern GUI framework
- **Apache Hadoop**: Distributed file system
- **Docker**: Containerization platform
- **WebHDFS**: REST API for HDFS

## 📧 Contact

Project Link: [https://github.com/yourusername/hdfs-file-browser](https://github.com/yourusername/hdfs-file-browser)

## 🔄 Updates

- **v1.0.0** (2024): Initial release with GUI and terminal
  - Modern CustomTkinter interface
  - Integrated HDFS terminal
  - Smart error handling
  - Docker support

---

**Note**: This application uses WebHDFS REST API. Ensure your HDFS cluster has WebHDFS enabled.
