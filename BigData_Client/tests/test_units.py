"""No Docker needed: pytest tests/test_units.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as web  # noqa: E402
from bdc import dashboards, docker, hdfs, kafka, sql, tools  # noqa: E402
from bdc.docker import ToolError  # noqa: E402


def box(name, running=True, ports=None):
    return {"name": name, "running": running, "ports": ports or {}, "status": "", "image": ""}


def test_split_keeps_semicolons_in_quotes_and_drops_comments():
    assert sql.split("select ';' ; -- a; b\nselect 2 /* ; */;\n;") == ["select ';'", "select 2"]
    assert sql.split(r"select 'it\'s; ok'") == [r"select 'it\'s; ok'"]
    assert sql.split("select /*+ MAPJOIN(a) */ 1") == ["select /*+ MAPJOIN(a) */ 1"]


@pytest.mark.parametrize("bad", ["x", "", None, "/a\x00b"])
def test_bad_paths(bad):
    with pytest.raises(ToolError):
        hdfs.clean(bad)


def test_path_cannot_climb_out():
    assert hdfs.clean("/a/../../b//c/") == "/b/c"


@pytest.mark.parametrize("p", ["/", "/user", "/user/root", hdfs.TRASH])
def test_important_folders_are_protected(p):
    with pytest.raises(ToolError):
        hdfs.guard(p)


@pytest.mark.parametrize("n", ["", " ", "..", "a/b", "a:b", "a\\b"])
def test_bad_names(n):
    with pytest.raises(ToolError):
        hdfs.clean_name(n)


def test_patterns_in_names_are_escaped():
    assert hdfs.shell_path("/a [1]*.txt") == r"/a \[1\]\*.txt"


def test_messages_with_line_breaks_and_no_key():
    out = ("CreateTime:5\x01Partition:0\x01Offset:7\x01null\x01{\"a\":1}\n"
           "CreateTime:6\x01Partition:1\x01Offset:8\x01k\x01line 1\nline 2\n")
    a, b = kafka.parse(out)
    assert a["key"] is None and a["value"] == '{"a":1}'
    assert b["value"] == "line 1\nline 2" and b["offset"] == 8


def test_influx_tables_with_different_columns_become_one():
    t = dashboards.table("#datatype,string,long,double\r\n,result,table,_value\r\n,,0,1.5\r\n\r\n"
                         "#datatype,string,long,string\r\n,result,table,name\r\n,,1,\"a,b\"\r\n")
    assert t["columns"] == ["_value", "name"] and t["rows"] == [["1.5", None], [None, "a,b"]]


def test_docker_sizes():
    assert docker.to_bytes("1.5GiB") == int(1.5 * 2**30) and docker.to_bytes("512MiB") == 512 * 2**20


def test_ports_of_a_stopped_container_come_from_its_settings():
    c = docker.describe({"Name": "/x", "State": {}, "Config": {}, "NetworkSettings": {"Ports": {}},
                         "HostConfig": {"PortBindings": {"8081/tcp": [{"HostPort": "8082"}]}}})
    assert c["ports"] == {8081: 8082}


def test_starts_only_what_exists_and_dependencies_first(monkeypatch):
    here = {n: box(n, False) for n in ("namenode", "datanode", "kafka", "flume-agent2")}
    started = []
    monkeypatch.setattr(docker, "containers", lambda: here)
    monkeypatch.setattr(docker, "change", lambda n, a: started.append((n, a)))
    assert tools.start_tool("flume") == ["kafka", "namenode", "datanode", "flume-agent2"]
    assert all(a == "start" for _, a in started)
    with pytest.raises(ToolError, match="no container"):
        tools.start_tool("hive")


def test_a_running_lab_broker_wins_over_a_stopped_one(monkeypatch):
    monkeypatch.setattr(docker, "containers", lambda: {"kafka": box("kafka", False), "kafka-lab-broker": box("kafka-lab-broker")})
    assert tools.need("kafka") == "kafka-lab-broker"


# ---------- who may use the server ----------

@pytest.fixture
def client():
    web.app.testing = True
    return web.app.test_client()


BASE = f"http://localhost:{web.PORT}"


def test_needs_the_page_first(client):
    assert client.get("/api/jobs", base_url=BASE).status_code == 401
    assert client.get("/", base_url=BASE).status_code == 200
    assert client.get("/api/jobs", base_url=BASE).status_code == 200


def test_other_sites_are_refused(client):
    client.get("/", base_url=BASE)
    assert client.get("/", base_url="http://evil.example:8500").status_code == 403
    assert client.post("/api/hdfs/erase", json={"all": True}, base_url=BASE).status_code == 403
    assert client.post("/api/hdfs/erase", json={"all": True}, base_url=BASE,
                       headers={"X-BDC": "1", "Origin": "http://localhost:3000"}).status_code == 403


def test_erase_needs_a_target(client):
    client.get("/", base_url=BASE)
    r = client.post("/api/hdfs/erase", json={}, base_url=BASE, headers={"X-BDC": "1"})
    assert r.status_code == 400
