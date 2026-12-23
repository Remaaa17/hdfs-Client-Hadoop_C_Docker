"""One live picture of the crypto project. Every part is asked at the same time; one that fails does not stop the rest."""
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import compute, dashboards, hdfs, kafka, tools
from .docker import ToolError

TOPICS = ["crypto-trades-bybit", "crypto-trades-kraken"]
_last = {}
_lock = threading.Lock()


def ask(f):
    try:
        return {"ok": True, **f()}
    except ToolError as e:
        return {"ok": False, "note": str(e)}
    except Exception as e:  # an unexpected answer from one tool
        return {"ok": False, "note": f"Unexpected answer: {type(e).__name__}"}


def topics():
    end, now = kafka.offsets(-1), time.time()
    out = {}
    for t in TOPICS:
        total = sum(v for (n, _), v in end.items() if n == t)
        before = _last.get(t)
        rate = None
        if before and 3 <= now - before[0] <= 600 and total >= before[1]:
            rate = (total - before[1]) / (now - before[0])
        _last[t] = (now, total)
        out[t.rsplit("-", 1)[1]] = {"messages": total, "per_second": rate}
    return out


def flume():
    tools.need("flume", "Flume")
    g = next((g for g in kafka.groups() if g["name"] == "flume-hdfs-consumer"), None)
    return {"lag": g["lag"] if g else None, "active": bool(g and g["active"])}


def flink():
    f = compute.flink()
    run = [j["name"] for j in f["jobs"] if j["state"] == "RUNNING"]
    return {"jobs": run, "ok": bool(run), **({} if run else {"note": "Flink is on but has no running job. "
                                                             "It forgets its jobs after every restart."})}


def influx():
    t = dashboards.flux('from(bucket: "crypto-realtime") |> range(start: -1h) '
                        '|> filter(fn: (r) => r._measurement == "flink_metrics" or r._measurement == "flink_spread") '
                        '|> keep(columns: ["_time", "_measurement"]) |> group() |> max(column: "_time")')
    if not t["rows"]:
        return {"ok": False, "note": "No new result from Flink in the last hour."}
    return {"newest": t["rows"][0][t["columns"].index("_time")]}


def airflow():
    tools.need("airflow", "Airflow")
    return {}


def look():
    parts = {"kafka": topics, "flume": flume, "flink": flink, "influxdb": influx, "airflow": airflow,
             "hdfs": lambda: hdfs.summary("/crypto"),
             "spark": lambda: {"container": tools.need("spark-master", "Spark")},
             "grafana": lambda: {"container": tools.need("grafana", "Grafana")},
             "producers": lambda: {"names": [tools.need(p, p) for p in ("producer-bybit", "producer-kraken")]}}
    if not _lock.acquire(timeout=90):
        raise ToolError("The last check is still running.", 503)
    try:
        with ThreadPoolExecutor(len(parts)) as pool:
            done = {k: pool.submit(ask, f) for k, f in parts.items()}
            return {"at": time.time(), "parts": {k: v.result() for k, v in done.items()}}
    finally:
        _lock.release()
