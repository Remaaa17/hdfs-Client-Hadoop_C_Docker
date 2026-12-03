# Changelog

All notable changes to HDFS Client will be documented in this file.

## [2.0.0] - 2026-12-03

### ✨ Added
- **Real Docker Terminal Integration**
  - Execute any bash command directly in Docker namenode container
  - Full Hadoop ecosystem support (HDFS, YARN, MapReduce)
  - Real-time command execution with actual error messages
  - Support for pipes, redirects, and complex bash commands

- **Command History**
  - Navigate previous commands with UP/DOWN arrow keys
  - Auto-save command history during session
  - Works exactly like bash terminal history

- **Theme Support**
  - Light/Dark mode toggle
  - Fixed text visibility issues in light mode
  - Dynamic color adaptation for file lists and selections
  - Professional appearance in both modes

- **Comprehensive Help System**
  - Detailed command reference for HDFS, YARN, MapReduce
  - Verified commands that actually work in your Docker setup
  - Quick examples and use cases
  - Troubleshooting tips

- **Enhanced Terminal UI**
  - Professional terminal prompt: `root@namenode:/#`
  - Color-coded output (commands, errors, success messages)
  - Clear visual separation of command and output
  - Improved welcome message with feature overview

### 🔧 Improved
- **Terminal Functionality**
  - Removed fixed command set - now supports ANY bash command
  - Better error handling with real Docker container errors
  - Removed references to non-installed tools (Hive, Pig, Spark, HBase)
  - Updated help to only show available commands

- **User Interface**
  - Renamed application title from "HDFS File Browser" to "HDFS Client"
  - Improved header with better branding
  - Enhanced status bar with real-time information
  - Better file list rendering in both themes

- **Documentation**
  - Added comprehensive README.md
  - Created CHANGELOG.md
  - Detailed usage examples
  - Troubleshooting guide

### 🐛 Fixed
- Fixed download functionality - verified working with test
- Fixed light mode text visibility (black text on light background)
- Fixed file selection highlighting in both themes
- Corrected terminal command execution flow
- Removed duplicate help sections

### 🗑️ Removed
- Removed custom command handlers (ls, cd, mkdir, etc.) - now uses real bash
- Removed emoji icons from buttons and interface
- Removed references to unavailable tools (Hive, Pig, Spark, HBase)
- Removed unnecessary documentation files from repository

### 📝 Technical Changes
- Refactored `execute_terminal_command()` to use subprocess for real bash execution
- Added `_terminal_history_up()` and `_terminal_history_down()` methods
- Updated `_toggle_theme()` to handle file list color changes
- Modified `_display_files()` for dynamic theme colors
- Updated `_select_file()` for theme-aware selection highlighting

### 📚 Files Changed
- `file_browser.py` - Major refactor with terminal and theme improvements
- `main.py` - Updated title and console output
- `README.md` - Complete rewrite with detailed documentation
- `CHANGELOG.md` - New file for version tracking

## [1.0.0] - 2026-11-30

### Initial Release
- Basic HDFS file browser with GUI
- File upload and download functionality
- Simple terminal with predefined commands
- Dark mode only
- WebHDFS API integration
- Docker container support

---

## Upgrade Guide

### From v1.0.0 to v2.0.0

**New Features to Try:**
1. Open Terminal and press UP arrow - see command history
2. Run any bash command: `ps aux | grep hadoop`
3. Toggle theme button to switch to light mode
4. Type `help` in terminal for comprehensive command list
5. Run MapReduce: `hadoop jar /opt/hadoop-*.jar wordcount /input /output`

**Breaking Changes:**
- None - all v1.0.0 features still work
- Terminal now accepts ANY command instead of predefined set

**Migration Steps:**
1. Pull latest code: `git pull origin main`
2. Install dependencies: `pip install -r requirements.txt`
3. Restart application: `python main.py`

---

## Future Plans

### v2.1.0 (Planned)
- [ ] Save command history to file (persist between sessions)
- [ ] Terminal command auto-complete
- [ ] Multiple terminal tabs
- [ ] File content viewer/editor in GUI
- [ ] Progress bars for large file uploads/downloads

### v3.0.0 (Planned)
- [ ] Add Hive support with separate Docker image
- [ ] Spark integration
- [ ] Job monitoring dashboard
- [ ] Cluster health monitoring
- [ ] User authentication

---

## Contributing

We welcome contributions! To contribute:

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m "Add feature"`
4. Push to branch: `git push origin feature-name`
5. Submit Pull Request

---

**Repository:** https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker
