"""HBase through its Java API, called from a small Ruby script inside the HBase container."""
import base64
import re
from pathlib import Path

from . import docker, tools
from .docker import ToolError

RUN = 'f=/tmp/.bdc-hbase-$$.rb; cat > "$f"; hbase org.jruby.Main "$f" "$@"; c=$?; rm -f "$f"; exit $c'


def call(action, *args):
    c = tools.need("hbase-master", "HBase")
    code = (Path(__file__).parent / "inside" / "hbase.rb").read_bytes()
    given = ["=" + base64.b64encode(str(a).encode()).decode() for a in args]
    out = docker.execute(c, ["bash", "-c", RUN, "_", action, *given], 120, data=code)
    return [[readable(base64.b64decode(f)) for f in line.split("\t")[1:]]
            for line in out.splitlines() if line.startswith("@@BDC\t")]


def readable(b):
    """Text stays text. Numbers stored as bytes are shown as \\x00\\x01, like the HBase shell does."""
    try:
        s = b.decode("utf-8")
        if all(c.isprintable() or c in "\n\t" for c in s):
            return s
    except UnicodeDecodeError:
        pass
    return "".join(chr(x) if 32 <= x < 127 else f"\\x{x:02X}" for x in b)


def table_name(t):
    if not re.fullmatch(r"([\w]+:)?[\w][\w.\-]*", t or ""):
        raise ToolError("A table name uses letters, digits, _ . and -, with an optional namespace, like shop:orders.")
    return t


def tables():
    return [{"name": r[0], "enabled": r[1] == "true", "families": r[2:]} for r in call("tables")]


def scan(table, start="", limit=50):
    limit = max(1, min(int(limit), 500))
    rows, at = [], {}
    for key, family, qualifier, value, ts in call("scan", table_name(table), start, limit + 1):
        if key not in at:
            at[key] = {"key": key, "cells": []}
            rows.append(at[key])
        at[key]["cells"].append({"column": f"{family}:{qualifier}", "value": value, "time": int(ts)})
    # one row more than asked for: its key is where the next page starts
    return {"rows": rows[:limit], "next": rows[limit]["key"] if len(rows) > limit else None}


def put(table, row, column, value):
    family, _, qualifier = (column or "").partition(":")
    if not row or not family or not qualifier:
        raise ToolError("Give a row key and a column written as family:name.")
    call("put", table_name(table), row, family, qualifier, value)


def create(table, families):
    families = [f.strip() for f in families if f.strip()]
    if not families or not all(re.fullmatch(r"\w[\w\-]*", f) for f in families):
        raise ToolError("Give at least one column family, using letters, digits and _.")
    call("create", table_name(table), *families)
