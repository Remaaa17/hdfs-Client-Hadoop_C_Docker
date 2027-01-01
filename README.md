# HDFS Client

**Learn Hadoop HDFS by using it.** Do each step in a real terminal or with the mouse, see the command behind every click, and let the client check your work on your own HDFS.

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)
![Docker](https://img.shields.io/badge/docker-required-2496ed)
![Hadoop 3.2.1](https://img.shields.io/badge/hadoop-3.2.1-f3c623)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

![The Learn HDFS page, with arrows that explain each part](docs/images/01-learn.png)

**Contents:** [Video and presentation](#video-and-presentation) · [Who it is for](#who-it-is-for) · [Quick start](#quick-start) · [Your first lesson](#your-first-lesson) · [Guided tour](#guided-tour) · [Command cheat sheet](#command-cheat-sheet) · [Other tools](#other-tools) · [Problems and fixes](#problems-and-fixes) · [For developers](#for-developers)

## Video and presentation

[![Preview of the demo video](https://raw.githubusercontent.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/main/docs/video/preview.gif?v=2?v=2)](https://cdn.jsdelivr.net/gh/Remaaa17/hdfs-Client-Hadoop_C_Docker@f337fb93171b/docs/video/HDFS_Client_demo.mp4)

**[Watch the demo video](https://cdn.jsdelivr.net/gh/Remaaa17/hdfs-Client-Hadoop_C_Docker@f337fb93171b/docs/video/HDFS_Client_demo.mp4)** (2 minutes 25 seconds, with music). It shows how a click becomes a real command, both versions, and the next step. It was filmed on a demo setup that replays prices recorded by the crypto project.

[![Four slides of the presentation](https://raw.githubusercontent.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/main/docs/images/presentation.jpg)](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/blob/main/presentation/slides.pdf)

**[Open the presentation](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/blob/main/presentation/slides.pdf)** (13 slides, PDF). The animated version is in the [main branch](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/tree/main/presentation), with the client for the crypto project.

## Who it is for

- **Students** who meet HDFS for the first time and want to practise on something real.
- **Teachers** who need the same exercises on every computer.
- **Anyone** who uses HDFS in Docker and wants to browse, upload and organise files without typing.

It works with your own HDFS containers. It is not tied to one project or data set.

## Quick start

**You need** [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Python 3.9 or newer](https://www.python.org/downloads/) and about 4 GB of free memory.

**1. Get the code**

```powershell
git clone -b learn-hdfs https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker
```

**2. Create HDFS** (only the first time)

```powershell
cd docker
copy .env.example .env
docker compose up -d namenode datanode
cd ..
```

Do you already have HDFS in Docker? Skip this step. The client looks for containers named `namenode` and `datanode`, also with a project name around them, such as `school-namenode-1`.

**3. Start the client**

Double-click `BigData_Client\run.bat`. The first start installs three small packages. The page then opens at **http://localhost:8500**.

<details>
<summary>On Mac or Linux</summary>

```bash
cp docker/.env.example docker/.env
(cd docker && docker compose up -d namenode datanode)
cd BigData_Client
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The client is made for Windows. This way has not been tried on a Mac.
</details>

## Your first lesson

Open **Learn HDFS**. Each step can be done in two ways, and both count:

| | In the terminal | In the GUI |
|---|---|---|
| 1. Make a folder | `hdfs dfs -mkdir /practice` | HDFS files, then **New folder** |
| 2. Add a file | `hdfs dfs -put students.csv /practice/` | Drop the file on the list |
| 3. Read it | `hdfs dfs -cat /practice/students.csv` | Click its name |

Press **Check** and the client looks at your HDFS to see if it worked. The eight lessons go from the first `ls` to permissions, blocks and copies:

1. Look around
2. Make folders
3. Put files in and read them
4. Copy, move and rename
5. Measure space
6. Permissions
7. Blocks and copies
8. Delete safely

Most lessons end with **Your turn**: a task without the command, with the answer hidden until you ask. All lessons work inside `/practice`, so your other files are not touched. To start in the middle, press **Create the practice files**.

## Guided tour

The arrows show what each part does. Click a picture to see it larger.

### 1. HDFS files

Move through folders, preview, upload, rename, move, change permissions and delete. The line under the buttons always shows the same action as a command.

![HDFS files with arrows](docs/images/02-hdfs-files.png)

### 2. See the command while you work

Every form writes its command as you type, so the GUI teaches the terminal.

![The New folder form with arrows](docs/images/03-command-in-form.png)

### 3. Command guide

Commands for HDFS and ten other tools, each with a short explanation. **Open in terminal** types the command in the right container and leaves Enter to you.

![The command guide with arrows](docs/images/04-command-guide.png)

### 4. HDFS trash

Files you delete in the GUI come here first. In the terminal, `-rm` deletes for good unless trash is on in Hadoop's settings.

![HDFS trash with arrows](docs/images/05-hdfs-trash.png)

### 5. Terminal

A real terminal in any running container, in tabs.

![The terminal with arrows](docs/images/06-terminal.png)

### 6. Containers

See what runs, start and stop it, and read its log.

![The containers page with arrows](docs/images/07-containers.png)

## Command cheat sheet

| To do this | In the terminal | In the GUI |
|---|---|---|
| List a folder | `hdfs dfs -ls /practice` | HDFS files |
| Make folders | `hdfs dfs -mkdir -p /practice/data` | New folder |
| Upload | `hdfs dfs -put /tmp/a.csv /practice/` | Upload, or drop the file |
| Download | `hdfs dfs -get /practice/a.csv /tmp/` | Download |
| Read a file | `hdfs dfs -cat /practice/a.csv` | Click its name |
| Copy | `hdfs dfs -cp /practice/a.csv /practice/b.csv` | Terminal only |
| Move or rename | `hdfs dfs -mv /practice/b.csv /practice/c.csv` | Move, Rename |
| Delete | `hdfs dfs -rm /practice/c.csv` | Delete, which can be undone |
| Permissions | `hdfs dfs -chmod 640 /practice/a.csv` | Access |
| Size of a folder | `hdfs dfs -du -h /practice` | Below the file list |
| Free space | `hdfs dfs -df -h /` | Top of the page |
| Blocks of a file | `hdfs fsck /practice/a.csv -files -blocks` | Terminal only |

`/tmp` here is the container's own disk. To bring a file there from your computer: `docker cp a.csv namenode:/tmp/`.

## Other tools

HDFS is all you need. If your computer also has containers for **Hive, HBase, Spark, YARN, Kafka, Flink, Flume, Airflow, InfluxDB or Grafana**, their pages appear in the menu by themselves. The command guide covers all of them except Grafana, which has its own page.

To add one, name it in the `docker` folder, for example `docker compose up -d kafka kafka-ui` or `spark-master spark-worker`. Hive is in `docker-compose-full.yml`. Before using Airflow, choose your own password in `.env`.

## How it works

```mermaid
flowchart LR
    B[Your browser] <--> A[HDFS Client<br/>Python, port 8500]
    A -->|web API| N[NameNode:<br/>names, folders, checks]
    A -->|docker command| C[Containers:<br/>terminals and file contents]
```

- **Only your computer can open the page.** Do not put it on a server: whoever opens it controls your containers.
- **It never creates or removes containers.** It only starts and stops the ones you have.
- **An upload is checked before it gets its name.** An interrupted upload leaves nothing behind.

More detail: [design notes](BigData_Client/docs/DESIGN.md).

## Problems and fixes

| What you see | What to do |
|---|---|
| "Docker is not running" | Open Docker Desktop and wait until it says running |
| "HDFS has no container" | Do step 2 of the [quick start](#quick-start) |
| "HDFS does not answer yet" or safe mode | Wait about a minute after starting it |
| A command takes several seconds | This is normal: each `hdfs` command starts a Java program. Stop tools you do not need on the Containers page |
| `mkdir: File exists` | You already have the folder. Go to the next step |
| `put: File exists` | Add `-f` after `-put` to replace the file |
| `ls: No such file or directory` | HDFS paths start with `/`. Check the spelling with `hdfs dfs -ls /` |
| Another program uses the same port | Stop it, or start the client with `run.bat --port 8501` |

## For developers

```
├── BigData_Client/        the client
│   ├── run.bat            starts it on Windows
│   ├── app.py             web server and addresses
│   ├── bdc/               one file for each tool
│   │   └── lessons.json   the lessons and the command guide
│   ├── static/            the pages, no build step
│   └── tests/
├── docker/                containers for the tools
├── docs/images/           pictures in this guide
└── HDFS_Client/           version 2, the desktop app
```

**Add a lesson** by editing `bdc/lessons.json`; no code is needed. A step has a text, a command, how to do it in the GUI, and a check such as `{"file": "/practice/data/students.csv"}`.

```bash
cd BigData_Client
pip install -r requirements.txt pytest
pytest tests/test_units.py                            # no Docker needed
BDC_BENCH=1 pytest tests/test_bench.py -k lesson      # runs every lesson on your HDFS
```

**What was tested** (December 2026, Windows 11, Hadoop 3.2.1): every command in the eight lessons, and the Hive, HBase and YARN commands in the guide, on real containers. The commands for Spark, Kafka, Flink, Flume, Airflow and InfluxDB were only partly tried.

**Built with** Python, [Flask](https://flask.palletsprojects.com), plain JavaScript and [xterm.js](https://xtermjs.org).

## Versions

- **3.0** (December 2026): new client in the browser, with lessons, a command guide and pages for other tools.
- **2.0:** desktop app with a terminal and themes. Still here in [HDFS_Client](HDFS_Client/README.md).
- **1.0:** first HDFS file browser.

## License

[MIT](LICENSE). xterm.js is included under its own [MIT license](BigData_Client/static/vendor/LICENSE-xterm.txt).
