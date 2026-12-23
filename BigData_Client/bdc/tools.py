"""Which containers belong to which tool. Covers the course lab, the Kafka labs and the crypto project."""
from . import docker
from .docker import ToolError

# part: the container names it can have, best first
PARTS = {
    "namenode": ["namenode"],
    "datanode": ["datanode"],
    "resourcemanager": ["resourcemanager"],
    "nodemanager": ["nodemanager"],
    "historyserver": ["historyserver"],
    "hive-db": ["hive-metastore-db", "hive-postgres"],
    "hive-metastore": ["hive-metastore"],
    "hive-server": ["hive-server", "hiveserver"],
    "hbase-master": ["hbase-master"],
    "hbase-regionserver": ["hbase-regionserver"],
    "spark-master": ["spark-master"],
    "spark-worker": ["spark-worker"],
    "zookeeper": ["kafka-lab-zookeeper", "kafka-cluster-zookeeper"],
    "kafka": ["kafka", "kafka-lab-broker", "kafka-cluster-broker-1"],
    "kafka-2": ["kafka-cluster-broker-2"],
    "kafka-3": ["kafka-cluster-broker-3"],
    "kafka-ui": ["kafka-ui"],
    "producer-bybit": ["producer-bybit"],
    "producer-kraken": ["producer-kraken"],
    "flink-jobmanager": ["flink-jobmanager"],
    "flink-taskmanager": ["flink-taskmanager"],
    "flink-influx-writer": ["flink-influx-writer"],
    "flume": ["flume-agent2"],
    "influxdb": ["influxdb"],
    "grafana": ["grafana"],
    "airflow-db": ["bigdatap-airflow-db", "airflow-postgres"],
    "airflow": ["bigdatap-airflow", "airflow-webserver"],
    "airflow-scheduler": ["airflow-scheduler"],
    "jupyter": ["jupyter"],
    "zeppelin": ["zeppelin"],
}

# id, name, page, main part, all parts, tools that must run first, web page port inside the container
TOOLS = [
    ("hdfs", "HDFS", "hdfs", "namenode", ["namenode", "datanode"], [], 9870),
    ("hbase", "HBase", "hbase", "hbase-master", ["hbase-master", "hbase-regionserver"], ["hdfs"], 16010),
    ("hive", "Hive", "hive", "hive-server", ["hive-db", "hive-metastore", "hive-server"], ["hdfs"], 10002),
    ("spark", "Spark", "spark", "spark-master", ["spark-master", "spark-worker"], [], 8080),
    ("yarn", "YARN", "yarn", "resourcemanager", ["resourcemanager", "nodemanager", "historyserver"], ["hdfs"], 8088),
    ("kafka", "Kafka", "kafka", "kafka", ["zookeeper", "kafka", "kafka-2", "kafka-3", "kafka-ui"], [], None),
    ("flink", "Flink", "flink", "flink-jobmanager", ["flink-jobmanager", "flink-taskmanager"], [], 8081),
    ("flume", "Flume", "flume", "flume", ["flume"], ["kafka", "hdfs"], None),
    ("influxdb", "InfluxDB", "influxdb", "influxdb", ["influxdb"], [], 8086),
    ("grafana", "Grafana", "grafana", "grafana", ["grafana"], ["influxdb"], 3000),
    ("airflow", "Airflow", "airflow", "airflow", ["airflow-db", "airflow", "airflow-scheduler"], [], 8080),
    ("producers", "Crypto producers", "pipeline", "producer-bybit",
     ["producer-bybit", "producer-kraken", "flink-influx-writer"], ["kafka"], None),
    ("notebooks", "Notebooks", "overview", "jupyter", ["jupyter", "zeppelin"], [], None),
]
BY_ID = {t[0]: t for t in TOOLS}
PIPELINE = ["kafka", "hdfs", "influxdb", "producers", "flume", "flink", "grafana", "spark", "airflow"]


def find(part):
    """The container for a part: a running one if there is one, else a stopped one, else None."""
    here = docker.containers()
    have = [here[n] for n in PARTS[part] if n in here]
    return next((c for c in have if c["running"]), have[0] if have else None)


def need(part, label=None):
    """Name of a running container, or a message that says what to do."""
    c = find(part)
    label = label or part
    if c is None:
        raise ToolError(f"{label} has no container on this computer yet. Create it with your docker compose file.", 409)
    if not c["running"]:
        raise ToolError(f"{label} is stopped. Start it on the Overview page.", 409)
    return c["name"]


def url(part, inner, label=None):
    """Address of a tool's own web API, as seen from this computer."""
    need(part, label)
    port = find(part)["ports"].get(inner)
    if not port:
        raise ToolError(f"{label or part} is running, but its port {inner} is not open to this computer.", 409)
    return f"http://localhost:{port}"


def overview():
    rows, used = [], set()
    for tid, name, page, main, parts, needs, web in TOOLS:
        have = [c for c in (find(p) for p in parts) if c]
        used |= {c["name"] for c in have}
        m = find(main)
        up = sum(c["running"] for c in have)
        state = "missing" if not have else "running" if up == len(have) else "stopped" if not (m and m["running"]) else "partial"
        port = m and m["running"] and m["ports"].get(web)
        rows.append({"id": tid, "name": name, "page": page, "state": state, "containers": have,
                     "web": f"http://localhost:{port}" if port else None})
    ui = find("kafka-ui")
    if ui and ui["running"] and ui["ports"].get(8080):
        next(r for r in rows if r["id"] == "kafka")["web"] = f"http://localhost:{ui['ports'][8080]}"
    other = [c for n, c in sorted(docker.containers().items()) if n not in used]
    return {"tools": rows, "other": other, "setup": setup()}


def setup():
    """Which of the setups in this folder is running now."""
    up = {n for n, c in docker.containers().items() if c["running"]}
    if up & {"producer-bybit", "producer-kraken", "flume-agent2"}:
        return "Crypto project"
    if any(n.startswith("kafka-cluster-") for n in up):
        return "Kafka cluster lab"
    if any(n.startswith("kafka-lab-") for n in up):
        return "Kafka lab"
    return "Course lab" if up & {"namenode", "hbase-master", "hive-server", "spark-master"} else None


def start_tool(tid, seen=None):
    """Starts the containers of a tool that already exist, and what it depends on. Returns the names started."""
    seen = seen if seen is not None else set()
    if tid in seen or tid not in BY_ID:
        return []
    seen.add(tid)
    _, name, _, _, parts, needs, _ = BY_ID[tid]
    first, started = len(seen) == 1, []
    have = [c for c in (find(p) for p in parts) if c]
    if not have and first:
        raise ToolError(f"{name} has no container on this computer yet. Create it with your docker compose file.", 409)
    for n in needs:
        started += start_tool(n, seen)
    for c in have:
        if not c["running"]:
            docker.change(c["name"], "start")
            started.append(c["name"])
    return started


def start_pipeline():
    seen, started = set(), []
    for t in PIPELINE:
        started += start_tool(t, seen)
    return started


def stop_tool(tid):
    if tid not in BY_ID:
        raise ToolError("Unknown tool.", 404)
    stopped = []
    for p in reversed(BY_ID[tid][4]):
        c = find(p)
        if c and c["running"]:
            docker.change(c["name"], "stop")
            stopped.append(c["name"])
    return stopped
