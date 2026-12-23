"""Hive SQL through beeline and Spark SQL through a small PySpark script. Both run as jobs."""
import base64
import json
from pathlib import Path

from . import docker, tools
from .docker import ToolError
from .jobs import Job

SEP, MARK, LIMIT = "\x01", "@@BDC", 5000
BEELINE = ('exec beeline -u jdbc:hive2://localhost:10000 -n root --silent=true --showHeader=true '
           '--outputformat=dsv --delimiterForDSV="$(printf "\\001")" "$@"')
SPARK = 'f=/tmp/.bdc-sql-$$.py; cat > "$f"; s=$(command -v spark-submit || echo /spark/bin/spark-submit); "$s" "$@" "$f"; c=$?; rm -f "$f"; exit $c'


def split(sql):
    """Splits at ; but not inside quotes or comments. Comments are dropped."""
    parts, now, i, quote = [], "", 0, None
    while i < len(sql):
        c, two = sql[i], sql[i:i + 2]
        if quote:
            now += c
            if c == "\\" and quote != "`" and i + 1 < len(sql):
                i += 1
                now += sql[i]
            elif c == quote:
                quote = None
        elif two == "--":
            i = sql.find("\n", i)
            if i < 0:
                break
            now += "\n"
        elif two == "/*" and sql[i:i + 3] != "/*+":
            end = sql.find("*/", i + 2)
            i = len(sql) if end < 0 else end + 1
            now += " "
        elif c == ";":
            parts.append(now)
            now = ""
        else:
            if c in "'\"`":
                quote = c
            now += c
        i += 1
    return [p.strip() for p in [*parts, now] if p.strip()]


class Rows:
    """Collects the table that beeline prints. With several statements only the last table is kept."""

    def __init__(self, limit, wait_for_mark):
        self.limit, self.waiting = limit, wait_for_mark
        self.columns, self.rows, self.more = None, [], False

    def line(self, job, line):
        if self.waiting:
            if line.strip() == MARK:
                self.waiting = False
            return True
        if self.columns is None:
            if not line.strip():
                return True
            self.columns = line.split(SEP)
        elif len(self.rows) >= self.limit:
            if not self.more:
                self.more = True
                job.stop(asked=False)
        elif line or len(self.columns) == 1:
            self.rows.append([None if v == "NULL" else v for v in line.split(SEP)])
        return True

    def result(self, job):
        if self.more:
            job.code = 0  # it was ended on purpose, the wanted rows are here
        return {"columns": self.columns or [], "rows": self.rows, "more": self.more}


def hive(sql, limit=1000):
    parts, limit = split(sql), max(1, min(int(limit), LIMIT))
    if not parts:
        raise ToolError("Write a query first.")
    args = []
    for p in parts[:-1]:
        args += ["-e", p + ";"]
    if len(parts) > 1:
        args += ["-e", f"SELECT '{MARK}' AS bdc;"]
    args += ["-e", parts[-1] + ";"]
    rows = Rows(limit, len(parts) > 1)
    c = tools.need("hive-server", "Hive")
    return Job(title(sql), "Hive", c, ["bash", "-c", BEELINE, "_", *args], on_line=rows.line, finish=rows.result)


def hive_tables(db):
    head, *rows = hive_now("SHOW TABLES IN " + name(db), header=True) or [[]]
    # Hive answers with one column. Spark's own SQL server puts the database in front
    at = head.index("tableName") if "tableName" in head else 0
    return [r[at] for r in rows]


def hive_now(sql, timeout=60, header=False):
    """For the table list: waits and returns the rows."""
    c = tools.need("hive-server", "Hive")
    out = docker.execute(c, ["bash", "-c", BEELINE, "_", "-e", sql + ";"], timeout)
    return [l.split(SEP) for l in out.splitlines() if l.strip()][0 if header else 1:]


def name(n):
    if not n or "`" in n:
        raise ToolError("This is not a valid name.")
    return f"`{n}`"


def title(sql):
    one = " ".join(sql.split())
    return one[:90] + ("…" if len(one) > 90 else "")


def spark(sql, limit=1000):
    parts, limit = split(sql), max(1, min(int(limit), LIMIT))
    if not parts:
        raise ToolError("Write a query first.")
    c = tools.need("spark-master", "Spark")
    code = (Path(__file__).parent / "inside" / "spark_sql.py").read_bytes()
    given = base64.b64encode(json.dumps({"sql": parts, "limit": limit}).encode()).decode()
    if len(given) > 100_000:
        raise ToolError("This query is too long.")
    found = {}

    def line(job, s):
        if s.startswith(MARK):
            found.update(json.loads(s[len(MARK):]))
            return True
        return False

    def done(job):
        if "error" in found:
            raise ToolError(found["error"])
        return {"columns": [], "rows": [], "more": False, **found}

    args = ["--master", "local[2]", "--driver-memory", "900m", "--conf", "spark.ui.showConsoleProgress=false",
            "--conf", "spark.hadoop.fs.defaultFS=hdfs://namenode:9000", "--conf", "spark.sql.session.timeZone=UTC"]
    return Job(title(sql), "Spark SQL", c, ["bash", "-c", SPARK, "_", *args], user="0", data=code,
               env={"BDC_GIVEN": given, "PYSPARK_PYTHON": "python3", "HADOOP_USER_NAME": "root",
                    "PYTHONIOENCODING": "utf-8"}, on_line=line, finish=done)
