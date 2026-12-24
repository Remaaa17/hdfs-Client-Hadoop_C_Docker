"""HDFS Client. Run it, and the page opens in your browser: python app.py"""
import argparse
import secrets
import socket
import threading
import webbrowser
from urllib.parse import quote, urlsplit

from flask import Flask, Response, abort, jsonify, make_response, request
from flask_sock import Sock

from bdc import compute, dashboards, docker, hbase, hdfs, jobs, kafka, learn, sql, terminal, tools
from bdc.docker import ToolError

PORT = 8500
app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config.update(TOKEN=secrets.token_urlsafe(32), HOSTS={f"localhost:{PORT}", f"127.0.0.1:{PORT}"},
                  SEND_FILE_MAX_AGE_DEFAULT=0, SOCK_SERVER_OPTIONS={"ping_interval": 25})
sock = Sock(app)


# ---------- only this page, on this computer ----------

def cookie():
    """Browsers share cookies between ports, so two clients on one computer need two names."""
    return "bdc_session_" + request.host.rpartition(":")[2]

@app.before_request
def guard():
    # stops other web sites that point their own name at this computer
    if request.host not in app.config["HOSTS"]:
        abort(403)
    if not request.path.startswith("/api/"):
        return
    if not secrets.compare_digest(request.cookies.get(cookie(), ""), app.config["TOKEN"]):
        return jsonify(error="The client was restarted. Reload this page."), 401
    origin = request.headers.get("Origin")
    if origin and urlsplit(origin).netloc != request.host:
        abort(403)
    if request.headers.get("Upgrade", "").lower() == "websocket" and not origin:
        abort(403)
    # a page from another address cannot add this header without permission, which is never given
    if request.method != "GET" and request.headers.get("X-BDC") != "1":
        abort(403)


@app.after_request
def headers(r):
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                                            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "no-referrer"
    return r


@app.errorhandler(ToolError)
def tool_error(e):
    return jsonify(error=str(e), **e.extra), e.status


@app.errorhandler(ValueError)
@app.errorhandler(TypeError)
def bad_value(e):
    app.logger.exception("bad value")
    return jsonify(error="One of the values is not valid."), 400


@app.errorhandler(500)
def broken(e):
    return jsonify(error="The client has a problem of its own. The black window shows the details."), 500


@app.get("/")
def home():
    r = make_response(app.send_static_file("index.html"))
    r.set_cookie(cookie(), app.config["TOKEN"], httponly=True, samesite="Strict")
    return r


def body(*names):
    d = request.get_json(silent=True) or {}
    return [d.get(n) for n in names]


def ok(value=None):
    return jsonify(value if value is not None else {"ok": True})


def arg(name, default=None):
    v = request.args.get(name, default)
    if v is None:
        raise ToolError(f"{name} is missing.")
    return v


# ---------- overview ----------

@app.get("/api/overview")
def api_overview():
    return ok(tools.overview())


@app.get("/api/stats")
def api_stats():
    return ok(docker.stats())


@app.post("/api/tools/<tid>/start")
def api_tool_start(tid):
    return ok({"started": tools.start_tool(tid)})


@app.post("/api/tools/<tid>/stop")
def api_tool_stop(tid):
    return ok({"stopped": tools.stop_tool(tid)})


@app.post("/api/containers/<name>/<action>")
def api_container(name, action):
    docker.change(name, action)
    return ok()


@app.get("/api/containers/<name>/logs")
def api_logs(name):
    return ok({"text": docker.logs(name, min(int(request.args.get("lines", 300)), 5000))})


@app.get("/api/jobs")
def api_jobs():
    return ok(jobs.listing())


@app.get("/api/jobs/<jid>")
def api_job(jid):
    return ok(jobs.get(jid).view(int(request.args.get("after", 0))))


@app.post("/api/jobs/<jid>/stop")
def api_job_stop(jid):
    jobs.get(jid).stop()
    return ok()


# ---------- HDFS ----------

@app.get("/api/hdfs/list")
def api_hdfs_list():
    return ok(hdfs.listing(arg("path")))


@app.get("/api/hdfs/exists")
def api_hdfs_exists():
    return ok({"item": hdfs.exists(hdfs.clean(arg("path")))})


@app.get("/api/hdfs/summary")
def api_hdfs_summary():
    return ok(hdfs.summary(arg("path")))


@app.get("/api/hdfs/health")
def api_hdfs_health():
    return ok(hdfs.health())


@app.get("/api/hdfs/preview")
def api_hdfs_preview():
    return ok(hdfs.preview(arg("path"), request.args.get("bytes", 65536)))


@app.get("/api/hdfs/download")
def api_hdfs_download():
    name, size, chunks = hdfs.download(arg("path"))
    return Response(chunks, mimetype="application/octet-stream", headers={
        "Content-Length": size, "Content-Disposition": f"attachment; filename*=UTF-8''{quote(name, safe='')}"})


@app.post("/api/hdfs/upload")
def api_hdfs_upload():
    return ok(hdfs.upload(arg("folder"), arg("name"), request.stream, request.content_length,
                          request.args.get("overwrite") == "1"))


@app.post("/api/hdfs/mkdir")
def api_hdfs_mkdir():
    return ok({"path": hdfs.mkdir(*body("folder", "name"))})


@app.post("/api/hdfs/move")
def api_hdfs_move():
    return ok({"path": hdfs.move(*body("from", "to"))})


@app.post("/api/hdfs/access")
def api_hdfs_access():
    hdfs.set_access(*body("path", "permission", "owner", "group"))
    return ok()


@app.post("/api/hdfs/trash")
def api_hdfs_trash():
    hdfs.trash(*body("path"))
    return ok()


@app.get("/api/hdfs/trash")
def api_hdfs_trash_list():
    return ok(hdfs.trash_list())


@app.post("/api/hdfs/restore")
def api_hdfs_restore():
    return ok({"path": hdfs.restore(*body("box"))})


@app.post("/api/hdfs/erase")
def api_hdfs_erase():
    box, everything = body("box", "all")
    if not box and everything is not True:
        raise ToolError("Choose what to delete.")
    hdfs.erase(box)
    return ok()


# ---------- SQL and HBase ----------

@app.post("/api/sql/<engine>")
def api_sql(engine):
    if engine not in ("hive", "spark"):
        abort(404)
    q, limit = body("sql", "limit")
    return ok(getattr(sql, engine)(q or "", limit or 1000).brief())


@app.get("/api/hive/databases")
def api_hive_databases():
    return ok([r[0] for r in sql.hive_now("SHOW DATABASES")])


@app.get("/api/hive/tables")
def api_hive_tables():
    return ok(sql.hive_tables(arg("db")))


@app.get("/api/hive/columns")
def api_hive_columns():
    rows = sql.hive_now(f"DESCRIBE {sql.name(arg('db'))}.{sql.name(arg('table'))}")
    return ok([{"name": r[0].strip(), "type": r[1].strip()} for r in rows if len(r) > 1 and r[0].strip() and r[0][0] != "#"])


@app.get("/api/hbase/tables")
def api_hbase_tables():
    return ok(hbase.tables())


@app.get("/api/hbase/scan")
def api_hbase_scan():
    return ok(hbase.scan(arg("table"), request.args.get("start", ""), request.args.get("limit", 50)))


@app.post("/api/hbase/<action>")
def api_hbase(action):
    table, row, column, value, families = body("table", "row", "column", "value", "families")
    if action == "put":
        hbase.put(table, row, column, value or "")
    elif action == "deleterow" and row:
        hbase.call("deleterow", hbase.table_name(table), row)
    elif action == "create":
        hbase.create(table, families or [])
    elif action == "drop":
        hbase.call("drop", hbase.table_name(table))
    else:
        abort(404)
    return ok()


# ---------- Kafka ----------

@app.get("/api/kafka/topics")
def api_kafka_topics():
    return ok(kafka.topics())


@app.get("/api/kafka/groups")
def api_kafka_groups():
    return ok(kafka.groups())


@app.get("/api/kafka/messages")
def api_kafka_messages():
    a = request.args
    return ok(kafka.messages(arg("topic"), a.get("count", 20), a.get("where", "latest"),
                             a.get("partition") or None, a.get("offset") or None))


@app.post("/api/kafka/<action>")
def api_kafka(action):
    topic, partitions, replication, key, value = body("topic", "partitions", "replication", "key", "value")
    topic = kafka.topic_name(topic)
    if action == "tail":
        return ok(kafka.tail(topic).brief())
    if action == "send":
        kafka.send(topic, key, value)
    elif action == "create":
        kafka.create(topic, partitions or 1, replication or 1)
    elif action == "grow":
        kafka.grow(topic, partitions)
    elif action == "delete":
        kafka.delete(topic)
    else:
        abort(404)
    return ok()


# ---------- Flink, YARN, Spark, Airflow ----------

@app.get("/api/flink")
def api_flink():
    return ok(compute.flink())


@app.get("/api/flink/<jid>")
def api_flink_job(jid):
    return ok(compute.flink_job(jid))


@app.post("/api/flink/<jid>/cancel")
def api_flink_cancel(jid):
    compute.flink_cancel(jid)
    return ok()


@app.get("/api/yarn")
def api_yarn():
    return ok(compute.yarn())


@app.post("/api/yarn/<app_id>/<action>")
def api_yarn_do(app_id, action):
    if action == "logs":
        return ok(compute.yarn_logs(app_id).brief())
    if action != "kill":
        abort(404)
    compute.yarn_kill(app_id)
    return ok()


@app.get("/api/spark")
def api_spark():
    return ok(compute.spark())


@app.post("/api/spark/submit")
def api_spark_submit():
    name, code, args, cluster = body("name", "code", "args", "cluster")
    return ok(compute.spark_submit(name, code or "", [str(a) for a in args or []], bool(cluster)).brief())


@app.get("/api/airflow")
def api_airflow():
    return ok(compute.airflow())


@app.get("/api/airflow/<dag>/runs")
def api_airflow_runs(dag):
    return ok(compute.airflow_runs(dag))


@app.get("/api/airflow/<dag>/tasks")
def api_airflow_tasks(dag):
    return ok(compute.airflow_tasks(dag, arg("run")))


@app.post("/api/airflow/<dag>/<action>")
def api_airflow_do(dag, action):
    compute.airflow_do(dag, action)
    return ok()


# ---------- dashboards ----------

@app.get("/api/grafana")
def api_grafana():
    return ok(dashboards.grafana())


@app.get("/api/influx/buckets")
def api_influx_buckets():
    return ok(dashboards.buckets())


@app.get("/api/influx/measurements")
def api_influx_measurements():
    return ok(dashboards.measurements(arg("bucket")))


@app.post("/api/influx/query")
def api_influx_query():
    return ok(dashboards.flux(*body("query")))


# ---------- lessons ----------

@app.get("/api/learn")
def api_learn():
    return ok(learn.BOOK)


@app.post("/api/learn/check")
def api_learn_check():
    return ok(learn.check(*body("step")))


@app.post("/api/learn/prepare")
def api_learn_prepare():
    return ok({"made": learn.prepare()})


@sock.route("/api/terminal/<container>")
def api_terminal(ws, container):
    try:
        terminal.serve(ws, container, request.args.get("rows"), request.args.get("cols"))
    except ToolError as e:
        ws.send(f"\x01error\n{e}\r\n".encode())


def main():
    a = argparse.ArgumentParser(description="HDFS Client")
    a.add_argument("--port", type=int, default=PORT)
    a.add_argument("--no-browser", action="store_true")
    o = a.parse_args()
    app.config["HOSTS"] = {f"localhost:{o.port}", f"127.0.0.1:{o.port}"}
    address = f"http://localhost:{o.port}"
    with socket.socket() as s:
        s.settimeout(1)
        if s.connect_ex(("127.0.0.1", o.port)) == 0:
            print(f"Port {o.port} is already used. If the client is already running, open {address}\n"
                  f"Otherwise choose another port: python app.py --port {o.port + 1}")
            return 1
    print(f"HDFS Client is running at {address}\nKeep this window open. Press Ctrl+C to stop.")
    if not o.no_browser:
        threading.Timer(1, webbrowser.open, [address]).start()
    app.run("127.0.0.1", o.port, threaded=True)


if __name__ == "__main__":
    raise SystemExit(main())
