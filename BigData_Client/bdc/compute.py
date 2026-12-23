"""Flink, YARN, Spark and Airflow: what is running, and starting or stopping it."""
import json
import re
from pathlib import Path

import requests

from . import docker, tools
from .docker import ToolError
from .jobs import Job

PROJECT = Path(__file__).resolve().parents[2]
CRYPTO = PROJECT / "BigDataP"
# only steps that never delete anything, as the script itself promises
STEPS = {"check": "Start and check the containers", "flink": "Start the two Flink jobs",
         "direct": "Start the one Flink job that writes straight to InfluxDB", "verify": "Check every part"}


def fetch(base, path, label, **kw):
    try:
        r = requests.request(kw.pop("method", "GET"), base + path, timeout=15, **kw)
        r.raise_for_status()
        return r.json() if r.content else {}
    except requests.HTTPError as e:
        raise ToolError(f"{label} answered with code {e.response.status_code}.", 502)
    except (requests.RequestException, ValueError):
        raise ToolError(f"{label} does not answer yet. If it was just started, try again in a minute.", 503)


# ---------- Flink ----------

def flink():
    base = tools.url("flink-jobmanager", 8081, "Flink")
    o = fetch(base, "/overview", "Flink")
    jobs = [{"id": j["jid"], "name": j["name"], "state": j["state"], "started": j["start-time"],
             "duration": j["duration"], "tasks": j["tasks"]} for j in fetch(base, "/jobs/overview", "Flink")["jobs"]]
    jobs.sort(key=lambda j: (j["state"] != "RUNNING", -j["started"]))
    return {"slots": o["slots-total"], "free": o["slots-available"], "managers": o["taskmanagers"],
            "version": o["flink-version"], "jobs": jobs, "crypto": (CRYPTO / "finish_project.ps1").exists()}


def flink_job(jid):
    base = tools.url("flink-jobmanager", 8081, "Flink")
    if not re.fullmatch(r"[0-9a-f]{32}", jid):
        raise ToolError("This is not a Flink job id.")
    j = fetch(base, f"/jobs/{jid}", "Flink")
    e = fetch(base, f"/jobs/{jid}/exceptions", "Flink")
    past = (e.get("exceptionHistory") or {}).get("entries") or []
    return {"name": j["name"], "state": j["state"],
            "steps": [{"name": v["name"], "parallelism": v["parallelism"], "status": v["status"],
                       "read": v["metrics"].get("read-records", 0), "written": v["metrics"].get("write-records", 0)}
                      for v in j["vertices"]],
            "error": e.get("root-exception") or (past[0].get("stacktrace") if past else None)}


def flink_cancel(jid):
    if not re.fullmatch(r"[0-9a-f]{32}", jid):
        raise ToolError("This is not a Flink job id.")
    fetch(tools.url("flink-jobmanager", 8081, "Flink"), f"/jobs/{jid}", "Flink", method="PATCH", params={"mode": "cancel"})


# ---------- YARN ----------

def yarn():
    base = tools.url("resourcemanager", 8088, "YARN")
    m = fetch(base, "/ws/v1/cluster/metrics", "YARN")["clusterMetrics"]
    apps = (fetch(base, "/ws/v1/cluster/apps?limit=100", "YARN").get("apps") or {}).get("app", [])
    return {"nodes": m["activeNodes"], "memory": m["totalMB"], "memory_used": m["allocatedMB"],
            "cores": m["totalVirtualCores"], "cores_used": m["allocatedVirtualCores"],
            "apps": sorted(({"id": a["id"], "name": a["name"], "type": a["applicationType"], "user": a["user"],
                             "state": a["state"], "result": a["finalStatus"], "progress": a["progress"],
                             "started": a["startedTime"], "seconds": a["elapsedTime"] / 1000,
                             "note": (a.get("diagnostics") or "")[:500]} for a in apps), key=lambda a: -a["started"])}


def app_id(i):
    if not re.fullmatch(r"application_\d+_\d+", i or ""):
        raise ToolError("This is not a YARN application id.")
    return i


def yarn_logs(i):
    return Job(f"Logs of {app_id(i)}", "YARN", tools.need("resourcemanager", "YARN"), ["yarn", "logs", "-applicationId", i])


def yarn_kill(i):
    docker.execute(tools.need("resourcemanager", "YARN"), ["yarn", "application", "-kill", app_id(i)], 60)


# ---------- Spark ----------

def spark():
    base = tools.url("spark-master", 8080, "Spark")
    m = fetch(base, "/json/", "Spark")
    apps = [{"id": a["id"], "name": a["name"], "state": a["state"], "started": a["starttime"],
             "seconds": a["duration"] / 1000} for a in m.get("activeapps", []) + m.get("completedapps", [])]
    live = []
    # a job run with local[2] is not listed by the master, only on its own page
    for inner in (4040, 4041, 4042, 4043):
        port = tools.find("spark-master")["ports"].get(inner)
        if not port:
            continue
        try:
            for a in requests.get(f"http://localhost:{port}/api/v1/applications", timeout=3).json():
                stages = requests.get(f"http://localhost:{port}/api/v1/applications/{a['id']}/stages", timeout=5).json()
                live.append({"id": a["id"], "name": a["name"], "web": f"http://localhost:{port}",
                             "done": sum(s["status"] == "COMPLETE" for s in stages), "stages": len(stages),
                             "tasks": sum(s["numCompleteTasks"] for s in stages if s["status"] == "ACTIVE"),
                             "of": sum(s["numTasks"] for s in stages if s["status"] == "ACTIVE")})
        except (requests.RequestException, ValueError, KeyError):
            pass
    return {"workers": [{"host": w["host"], "state": w["state"], "cores": w["cores"], "memory": w["memory"]}
                        for w in m.get("workers", [])], "apps": apps, "live": live}


SUBMIT = ('f="/tmp/.bdc-job-$$/$1"; shift; mkdir -p "${f%/*}"; cat > "$f"; '
          's=$(command -v spark-submit || echo /spark/bin/spark-submit); m=$1; shift; '
          '"$s" --master "$m" --driver-memory 900m --conf spark.ui.showConsoleProgress=false "$f" "$@"; '
          'c=$?; rm -rf "${f%/*}"; exit $c')


def spark_submit(name, code, args, cluster=False):
    if not re.fullmatch(r"[\w.\- ]+\.py", name or ""):
        raise ToolError("Choose a Python file (.py).")
    if not code.strip():
        raise ToolError("This file is empty.")
    worker = tools.find("spark-worker")
    if cluster and not (worker and worker["running"]):
        raise ToolError("The Spark worker is not running, so choose to run on the master.")
    master = "spark://spark-master:7077" if cluster else "local[2]"
    return Job(name, "Spark job", tools.need("spark-master", "Spark"), ["bash", "-c", SUBMIT, "_", name, master, *args],
               user="0", data=code.encode(),
               env={"PYSPARK_PYTHON": "python3", "HADOOP_USER_NAME": "root", "PYTHONIOENCODING": "utf-8"})


# ---------- Airflow ----------

def airflow_json(*args):
    out = docker.execute(tools.need("airflow", "Airflow"), ["airflow", *args, "-o", "json"], 120)
    # warnings can come before the answer; the answer starts a line with [
    for m in re.finditer(r"^\[", out, re.M):
        try:
            return json.JSONDecoder().raw_decode(out[m.start():])[0]
        except ValueError:
            pass
    return []


def dag(d):
    if not re.fullmatch(r"[\w.\-]+", d or ""):
        raise ToolError("This is not a workflow name.")
    return d


def airflow():
    return [{"id": d["dag_id"], "paused": str(d.get("paused", d.get("is_paused"))).lower() == "true",
             "file": d.get("filepath") or d.get("fileloc")} for d in airflow_json("dags", "list")]


def airflow_runs(d):
    return [{"id": r["run_id"], "state": r["state"], "started": r.get("start_date"), "ended": r.get("end_date")}
            for r in airflow_json("dags", "list-runs", "-d", dag(d))][:30]


def airflow_tasks(d, run):
    return [{"id": t["task_id"], "state": t["state"], "started": t.get("start_date"), "ended": t.get("end_date")}
            for t in airflow_json("tasks", "states-for-dag-run", dag(d), run)]


def airflow_do(d, what):
    if what not in ("trigger", "pause", "unpause"):
        raise ToolError("Unknown action.")
    docker.execute(tools.need("airflow", "Airflow"), ["airflow", "dags", what, dag(d)], 120)


# ---------- the crypto project's own script ----------

def crypto_step(step):
    if step not in STEPS:
        raise ToolError("Unknown step.")
    script = CRYPTO / "finish_project.ps1"
    if not script.exists():
        raise ToolError("finish_project.ps1 was not found in the BigDataP folder.", 404)
    return Job(STEPS[step], "Crypto project", host_argv=["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                                                         "-File", str(script), "-Step", step], cwd=str(CRYPTO))
