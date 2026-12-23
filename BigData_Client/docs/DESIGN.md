# Big Data Client: design

Agreed on 23 December 2026.

**Goal.** One client in the browser for every big data tool in this folder, for hands-on work, with the crypto pipeline as one page. The old HDFS_Client stays as it is.

**Must never happen.** Creating or recreating containers (HDFS could come back empty), replacing or deleting a file without asking, showing a password on the page.

## Approaches considered

| Way | For | Against |
|---|---|---|
| **Local web app in Python (chosen)** | Uses what the project already uses; runs beside the containers; opens in any browser | Needs a small server running |
| Bigger desktop app | No server | Nested pages, tables and terminals are hard in CustomTkinter |
| A ready product such as Hue | Many features | Heavy for a laptop that already runs the tools; no Flink, Airflow or crypto page |

## How it reaches the tools

- The `docker` command starts, stops and runs commands inside containers that already exist.
- File names and folders use the NameNode web API. File **contents** go through the NameNode container, so the DataNode port does not have to be open on Windows.
- Kafka, Hive, Spark, HBase, InfluxDB and Airflow run their own command line tool inside their own container, so their passwords never leave it.
- Flink, YARN and Spark status use their web APIs. The port is read from Docker, because the course lab and the crypto project use different ones.

## Safety

- Listens on 127.0.0.1 only, checks the address used, and refuses changes requested by other web pages.
- An upload is written to a temporary file, its size is checked, and only then does it take its final name.
- Deleting in HDFS moves to `/user/root/.Trash/client`. Emptying the trash, dropping a table and deleting a topic ask for the name first.

## Build order

1. Overview, HDFS files, Terminal
2. Kafka, Hive, Spark SQL, HBase
3. Flink, Flume, Spark jobs, YARN, Airflow
4. Dashboards, Pipeline

Each part has one file in `bdc/` (server) and one in `static/js/` (page), with tests in `tests/`.
