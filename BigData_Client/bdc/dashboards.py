"""InfluxDB queries and the list of Grafana dashboards."""
import csv
import io
import json
import re

from . import docker, tools
from .compute import CRYPTO
from .docker import ToolError

# the token stays inside the container, where InfluxDB's own settings already hold it
FLUX = ('exec influx query --raw ${DOCKER_INFLUXDB_INIT_ORG:+--org "$DOCKER_INFLUXDB_INIT_ORG"} '
        '${DOCKER_INFLUXDB_INIT_ADMIN_TOKEN:+--token "$DOCKER_INFLUXDB_INIT_ADMIN_TOKEN"} "$1"')
BUCKETS = FLUX.replace("query --raw", "bucket list --json").replace(' "$1"', "")


def flux(query, limit=2000):
    if not (query or "").strip():
        raise ToolError("Write a query first.")
    out = docker.execute(tools.need("influxdb", "InfluxDB"), ["sh", "-c", FLUX, "_", query], 60)
    return table(out, limit)


def table(out, limit=2000):
    """Flux CSV can hold several tables with different columns. They become one."""
    columns, rows, header = [], [], None
    for r in csv.reader(io.StringIO(out)):
        if not any(r) or r[0].startswith("#"):
            header = None
            continue
        if header is None:
            header = r
            if "error" in header:
                continue
            columns += [c for c in header if c and c not in ("result", "table") and c not in columns]
            continue
        row = dict(zip(header, r))
        if "error" in row:
            raise ToolError(row["error"])
        rows.append(row)
    return {"columns": columns, "rows": [[r.get(c) for c in columns] for r in rows[:limit]], "more": len(rows) > limit}


def buckets():
    out = docker.execute(tools.need("influxdb", "InfluxDB"), ["sh", "-c", BUCKETS], 30)
    return [b["name"] for b in json.loads(out) if not b["name"].startswith("_")]


def measurements(bucket):
    b = json.dumps(bucket)
    t = flux(f'import "influxdata/influxdb/schema"\nschema.measurements(bucket: {b}, start: -30d)')
    at = t["columns"].index("_value") if "_value" in t["columns"] else 0
    return [r[at] for r in t["rows"]]


def grafana():
    g = tools.find("grafana")
    port = g and g["running"] and g["ports"].get(3000)
    found = []
    for f in (CRYPTO / "grafana" / "provisioning" / "dashboards").glob("*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            found.append({"title": d["title"], "about": d.get("description") or "", "panels": len(d.get("panels", [])),
                          "url": f"http://localhost:{port}/d/{d['uid']}" if port and re.fullmatch(r"[\w\-]+", d["uid"]) else None})
        except (ValueError, KeyError, OSError):
            continue
    return {"running": bool(port), "web": f"http://localhost:{port}" if port else None,
            "dashboards": sorted(found, key=lambda d: d["title"])}
