# Big Data Client

**One page in your browser for your whole big data stack in Docker.** Browse HDFS, query Hive and Spark, read Kafka messages, follow Flink, YARN and Airflow jobs, and open a terminal in any container, without remembering a single command.

![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)
![Docker](https://img.shields.io/badge/docker-required-2496ed)
![Hadoop 3.2.1](https://img.shields.io/badge/hadoop-3.2.1-f3c623)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

![The overview page, with arrows that explain each part](docs/images/01-overview.png)

**Contents:** [Video and presentation](#video-and-presentation) · [Two versions](#two-versions) · [Features](#features) · [Quick start](#quick-start) · [Guided tour](#guided-tour) · [How it works](#how-it-works) · [Safety](#safety) · [Problems and fixes](#problems-and-fixes) · [For developers](#for-developers)

## Video and presentation

[![Preview of the demo video](docs/video/preview.gif)](https://cdn.jsdelivr.net/gh/Remaaa17/hdfs-Client-Hadoop_C_Docker@13ae1dfbecb6/docs/video/HDFS_Client_demo.mp4)

**[Watch the demo video](https://cdn.jsdelivr.net/gh/Remaaa17/hdfs-Client-Hadoop_C_Docker@13ae1dfbecb6/docs/video/HDFS_Client_demo.mp4)** (2 minutes 8 seconds, with music). It opens with the problem, eleven tools and eleven terminals, and how one browser page solves it. Then it shows how a click becomes a real command, both versions, and the next step. [Arabic subtitles](docs/video/HDFS_Client_demo_arabic.srt).

[![Four slides of the presentation](docs/images/presentation.jpg)](presentation/slides.pdf)

**[Open the presentation](presentation/slides.pdf)** (13 slides, PDF). For the animated version with speaker notes, download this repository and open `presentation/index.html` in a browser. The arrow keys change slides.

## Two versions

| | The project client | The guide |
|---|---|---|
| **For** | Running the [Kraken vs Bybit pipeline](https://github.com/Remaaa17/NTI_BigData_UseCase_-Lambda-architecture-pipeline) | People who are starting big data |
| **Opens on** | All the tools and their memory | HDFS lessons |
| **Only here** | Live pipeline map, starts every part in order | 8 lessons with 32 steps, checks, and the command behind each click |
| **Branch** | `main`, this page | [`learn-hdfs`](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/tree/learn-hdfs) |

## Features

| Area | Tools | What you can do |
|---|---|---|
| **Overview** | Docker | See what runs and its memory use, start and stop tools, read logs |
| **Storage** | HDFS, HBase | Drag and drop upload, preview, download, move, permissions, a trash with restore; browse and edit HBase rows |
| **Query** | Hive SQL, Spark SQL | Run and stop queries, query history, save results as CSV; Spark reads files in HDFS directly |
| **Streaming** | Kafka, Flink, Flume | Read, search, watch and send messages; see how far each reader is; follow and cancel Flink jobs |
| **Jobs** | Spark, YARN, Airflow | Run Python jobs, see progress and logs, start workflows |
| **Dashboards** | Grafana, InfluxDB | Open dashboards, explore measurements, run Flux queries |
| **Crypto pipeline** | All of them | A live map of the [Kraken vs Bybit project](https://github.com/Remaaa17/NTI_BigData_UseCase_-Lambda-architecture-pipeline) |
| **Terminal** | Any container | Real terminals in tabs, with no time limit |

It also has a light and a dark theme.

## Quick start

**You need** [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Python 3.9 or newer](https://www.python.org/downloads/) and 8 GB of memory (16 GB to run everything at once).

**1. Get the code**

```powershell
git clone https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker.git
cd hdfs-Client-Hadoop_C_Docker
```

**2. Create the containers** (only the first time)

```powershell
cd docker
copy .env.example .env
docker compose up -d namenode datanode
cd ..
```

This starts HDFS. Add the names of other services to the same command when you need them, for example `kafka kafka-ui`, `spark-master spark-worker` or `hbase-master hbase-regionserver`. Before using Airflow, choose your own password in `.env`.

Hive is in `docker-compose-full.yml`. Flink, Flume, InfluxDB and Grafana come with the [crypto project](https://github.com/Remaaa17/NTI_BigData_UseCase_-Lambda-architecture-pipeline). The client finds them by itself when they exist.

**3. Start the client**

Double-click `BigData_Client\run.bat`. The first start takes a minute because it installs three small packages. The page then opens at **http://localhost:8500**.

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

The client was built for Windows and tested on Linux. It has not been tried on a Mac.
</details>

## Guided tour

The arrows show what each part does. Click a picture to see it larger. The pictures use sample data.

### 1. HDFS files

Move through folders with the tree or the path, and drop files on the list to upload them. If a file with the same name exists, the client asks first.

![HDFS files page with arrows](docs/images/02-hdfs-files.png)

Click a file name to look inside without downloading it:

![File preview with arrows](docs/images/03-hdfs-preview.png)

### 2. HDFS trash

Files you delete or replace come here first, so a mistake is not the end.

![HDFS trash page with arrows](docs/images/04-hdfs-trash.png)

### 3. HBase tables

Read rows, jump to a key and change values without the HBase shell.

![HBase page with arrows](docs/images/05-hbase.png)

### 4. Hive SQL and Spark SQL

Both pages work the same way. Spark SQL can also read a file in HDFS directly:

```sql
SELECT * FROM parquet.`hdfs://namenode:9000/path/to/file.parquet` LIMIT 100
```

![Hive SQL page with arrows](docs/images/06-hive-sql.png)

### 5. Kafka

Reading messages here does not change the position of your own consumers.

![Kafka topic page with arrows](docs/images/07-kafka.png)

### 6. Jobs: YARN, Spark, Flink and Airflow

Each tool has its own page with its jobs, their state and their logs.

![YARN page with arrows](docs/images/10-jobs.png)

### 7. InfluxDB

![InfluxDB page with arrows](docs/images/11-influxdb.png)

### 8. Crypto pipeline

The whole project on one map, checked every 30 seconds. Moving lines carry live data.

![Crypto pipeline page with arrows](docs/images/08-pipeline.png)

### 9. Terminal

![Terminal page with arrows](docs/images/09-terminal.png)

### Dark theme

Use **Light or dark** at the bottom of the menu.

![The overview page in the dark theme](docs/images/dark-theme.png)

## How it works

```mermaid
flowchart LR
    B[Your browser] <--> A[Big Data Client<br/>Python, port 8500]
    A -->|docker command| C[Kafka, Hive, HBase, Spark,<br/>InfluxDB, Airflow, terminals]
    A -->|web API| D[HDFS NameNode, Flink,<br/>YARN, Spark status]
```

- The client runs on your computer and uses the `docker` command you already have. Nothing is installed in your containers.
- It finds containers by name and reads their ports from Docker, so it works with every setup in the `docker` folder and with the crypto project.
- HDFS file contents travel through the NameNode container, so uploads work without changing the Windows hosts file.

More detail: [design notes](BigData_Client/docs/DESIGN.md).

## Safety

- **Only your computer can open the page.** Do not put it on a server: whoever opens it controls your containers.
- **It never creates or removes containers.** It only starts and stops the ones you have.
- **An upload is checked before it gets its name.** An interrupted upload leaves nothing behind.
- **Deleting asks first.** HBase tables and Kafka topics have no trash, so you must type their name.
- **Passwords are never shown.** Tools that need one use the settings inside their own container.

## Problems and fixes

| What you see | What to do |
|---|---|
| "Docker is not running" | Open Docker Desktop and wait until it says running |
| A tool shows "No container" | Create it: `docker compose up -d <service>` in the `docker` folder |
| "Another program or container already uses the same port" | Stop the other one. The course lab and the crypto project share names and ports, so run one at a time |
| "HDFS does not answer yet" or safe mode | Wait about a minute after starting it |
| Hive does not connect | HiveServer2 can need several minutes for its first start. Check its log on the Overview page |
| Flink has no jobs after a restart | Flink forgets its jobs. For the crypto project, use the Start button on the Flink page |
| Docker is almost out of memory | Stop the tools you do not need on the Overview page |
| Port 8500 is already used | Run `run.bat --port 8501` |

## For developers

```
├── BigData_Client/        the client
│   ├── run.bat            starts it on Windows
│   ├── app.py             web server and addresses
│   ├── bdc/               one file for each tool
│   ├── static/            the pages, no build step
│   └── tests/
├── docker/                containers for the tools
├── docs/                  pictures and the demo video
├── presentation/          slides as a web page and a PDF
└── HDFS_Client/           version 2, the desktop app for HDFS only
```

```bash
cd BigData_Client
pip install -r requirements.txt pytest
pytest tests/test_units.py                  # no Docker needed
BDC_BENCH=1 pytest tests/test_bench.py      # needs all the containers running
```

**How it was tested.** HDFS file commands, Spark and the terminals were tested on real software, and Hive SQL on Spark's Hive-compatible server. The HDFS web API, Kafka, HBase, Flink, YARN, InfluxDB and Airflow pages were tested with stand-ins. If something behaves differently on your computer, please [open an issue](https://github.com/Remaaa17/hdfs-Client-Hadoop_C_Docker/issues).

**Built with** Python, [Flask](https://flask.palletsprojects.com), plain JavaScript and [xterm.js](https://xtermjs.org).

## Versions

- **3.0** (December 2026): new client in the browser, for all the tools instead of HDFS only. Added the missing settings files that the containers need to start.
- **2.0:** desktop app with a terminal and themes. Still here in [HDFS_Client](HDFS_Client/README.md).
- **1.0:** first HDFS file browser.

## License

[MIT](LICENSE). xterm.js is included under its own [MIT license](BigData_Client/static/vendor/LICENSE-xterm.txt).
