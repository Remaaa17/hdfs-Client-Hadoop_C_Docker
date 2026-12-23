# Big Data Client

One page in your browser for HDFS, HBase, Hive, Spark, Kafka, Flink, Flume, YARN, Airflow, Grafana and InfluxDB, plus a live map of the crypto pipeline and terminals in every container.

## Start

1. Open Docker Desktop.
2. Double-click `run.bat`. The first start takes a minute, because it installs three small packages.
3. The page opens at http://localhost:8500. Keep the black window open while you use it.

It needs Windows with Python 3.9 or newer. On Mac or Linux: `pip install -r requirements.txt`, then `python app.py`.

## Pages

| Page | What you can do |
|---|---|
| Overview | See what runs and how much memory it uses; start and stop tools; read logs |
| HDFS files | Folder tree, drag and drop upload with progress, preview, download, rename, move, permissions |
| HDFS trash | Restore what you deleted or replaced |
| HBase tables | Browse rows, change values, create and drop tables |
| Hive SQL, Spark SQL | Run queries, stop them, save the result as CSV. Spark reads files in HDFS directly |
| Kafka topics, groups | Read messages, watch them live, send one, create topics, see how far each reader is |
| Flink, Flume, Spark, YARN, Airflow | See jobs, their errors and logs; start, stop and run them |
| Grafana, InfluxDB | Open the dashboards; explore measurements and run Flux |
| Crypto pipeline | Live map: trades per second, waiting messages, newest result, HDFS size |
| Terminal | A real terminal in any running container, in tabs, with no time limit |

## Good to know

- **It only starts containers that already exist.** It never creates, recreates or removes one, because HDFS could then come back empty. Create them with your docker compose files.
- **The course lab and the crypto project share names and ports,** so only one can run at a time. If a port is taken, stop the other one first.
- **Only this computer can open the page.** Do not put it on a server: whoever opens it controls your containers.
- **Deleting in HDFS moves to a trash folder,** `/user/root/.Trash/client`. HBase tables and Kafka topics have no trash, so they ask you to type the name.
- **Some pages need a few seconds,** because Kafka, Hive, HBase and Airflow start a small program for each request.

## Tests

`pip install pytest`, then `pytest tests/test_units.py`. With the containers running, `tests/test_bench.py` also checks them when `BDC_BENCH=1` is set. It creates test files, a topic and a table and removes them again.

How it is built: [docs/DESIGN.md](docs/DESIGN.md). The terminal uses [xterm.js](https://xtermjs.org) (MIT license, in `static/vendor`).
