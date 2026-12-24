"""Against running containers. Set BDC_BENCH=1. Works in /bdc-test and, if it does not exist yet, /practice, and cleans up after itself."""
import io
import os
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bdc import compute, dashboards, docker, hbase, hdfs, jobs, kafka, learn, sql, terminal  # noqa: E402
from bdc.docker import ToolError  # noqa: E402

pytestmark = pytest.mark.skipif(not os.environ.get("BDC_BENCH"), reason="needs the containers")
D = "/bdc-test"


def wait(job, seconds=120):
    end = time.time() + seconds
    while job.status == "running" and time.time() < end:
        time.sleep(0.1)
    assert job.status != "running"
    return job


@pytest.fixture
def folder():
    if hdfs.exists(D):
        hdfs.api("DELETE", "DELETE", D, recursive="true")
    hdfs.mkdir("/", "bdc-test")
    yield D
    if hdfs.exists(D):
        hdfs.api("DELETE", "DELETE", D, recursive="true")


def put(folder, name, data, **kw):
    return hdfs.upload(folder, name, io.BytesIO(data), kw.pop("size", len(data)), **kw)


@pytest.mark.parametrize("name", ["a.txt", "odd [1] #50% * {x}?.txt", "عربي ملف.txt", "-rf"])
def test_file_round_trip(folder, name):
    data = os.urandom(700_000)
    put(folder, name, data)
    got = hdfs.download(f"{folder}/{name}")
    assert got[0] == name and b"".join(got[2]) == data
    hdfs.move(f"{folder}/{name}", f"{folder}/new {name}")
    assert [i["name"] for i in hdfs.listing(folder)["items"]] == [f"new {name}"]


def test_never_replaces_without_asking_and_keeps_the_old_one(folder):
    put(folder, "a.txt", b"old")
    with pytest.raises(ToolError, match="already exists"):
        put(folder, "a.txt", b"new")
    assert put(folder, "a.txt", b"new!", overwrite=True)["replaced"]
    assert hdfs.preview(f"{folder}/a.txt")["text"] == "new!"
    kept = next(t for t in hdfs.trash_list() if t["original"] == f"{folder}/a.txt")
    with pytest.raises(ToolError, match="exists again"):
        hdfs.restore(kept["box"])
    hdfs.move(f"{folder}/a.txt", f"{folder}/b.txt")
    hdfs.restore(kept["box"])
    assert hdfs.preview(f"{folder}/a.txt")["text"] == "old"


def test_half_an_upload_leaves_nothing(folder):
    with pytest.raises(ToolError, match="nothing was saved"):
        put(folder, "half.bin", b"123", size=10)
    assert hdfs.listing(folder)["items"] == [] and not [i for i in hdfs.listing(hdfs.UPLOADS)["items"] if not i["name"].endswith(".crc")]


def test_empty_file_and_gzip(folder):
    import gzip
    put(folder, "none.txt", b"")
    assert hdfs.preview(f"{folder}/none.txt")["text"] == ""
    put(folder, "z.txt.gz", gzip.compress(b"packed"))
    assert hdfs.preview(f"{folder}/z.txt.gz")["text"] == "packed"


def test_missing_file_says_so():
    with pytest.raises(ToolError, match="does not exist"):
        hdfs.download("/nothing-here")


def test_every_lesson_command_does_what_its_check_expects():
    if hdfs.exists("/practice"):
        pytest.skip("/practice exists, and this test would delete it")
    try:
        for step in learn.STEPS.values():
            if "check" in step:
                before = learn.check(step["id"])["ok"]
                assert not before, step["id"] + " was already true before the command"
            docker.execute("namenode", ["bash", "-c", step["cmd"]], 90, env={"HADOOP_CLIENT_OPTS": terminal.FAST})
            print("ran", step["id"], flush=True)
            if "check" in step:
                assert learn.check(step["id"])["ok"], step["id"]
        assert len(learn.prepare()) == 4 and learn.prepare() == []
    finally:
        if hdfs.exists("/practice"):
            hdfs.api("DELETE", "DELETE", "/practice", recursive="true")


def test_stop_ends_the_program_inside_the_container():
    j = jobs.Job("t", "t", "kafka", ["sh", "-c", "echo hello; sleep 987 & sleep 987"])
    time.sleep(1)
    assert "987" in docker.execute("kafka", ["ps", "ax"])
    j.stop()
    wait(j, 10)
    assert j.status == "stopped" and j.lines[0]["t"] == "hello"
    assert "987" not in docker.execute("kafka", ["ps", "ax"])


def test_hive():
    j = wait(sql.hive("select 1 as a, 'x,y' as b, null as c union all select 2, 'مرحبا', 'z'"))
    assert j.status == "done", j.error
    assert j.result["columns"] == ["a", "b", "c"] and sorted(j.result["rows"]) == [["1", "x,y", None], ["2", "مرحبا", "z"]]


def test_hive_keeps_the_last_result_of_several_and_stops_at_the_limit():
    j = wait(sql.hive("select 'first' as f; select id from range(100000)", limit=10))
    assert j.status == "done" and j.result["columns"] == ["id"] and len(j.result["rows"]) == 10 and j.result["more"]


def test_hive_table_list():
    wait(sql.hive("create table if not exists bdc_test as select 1 as id"))
    try:
        assert "bdc_test" in sql.hive_tables("default")
    finally:
        wait(sql.hive("drop table bdc_test"))


def test_hive_error_is_readable():
    j = wait(sql.hive("select * from no_such_table"))
    assert j.status == "failed" and "no_such_table" in j.error


def test_spark_sql():
    j = wait(sql.spark("create temp view v as select id, array(id, 2) as arr, date'2026-12-23' as d from range(5); select * from v", 3))
    assert j.status == "done", j.error
    assert j.result["columns"] == ["id", "arr", "d"] and j.result["rows"][0] == [0, "[0, 2]", "2026-12-23"] and j.result["more"]
    j = wait(sql.spark("select nope"))
    assert j.status == "failed" and "nope" in j.error and "\tat " not in j.error


def test_spark_submit():
    j = wait(compute.spark_submit("my job.py", "import sys\nprint('args', sys.argv[1:])", ["a b", "$HOME"]))
    assert j.status == "done" and any(l["t"] == "args ['a b', '$HOME']" for l in j.lines), j.error


def test_kafka():
    t = "bdc-test-topic"
    kafka.create(t, 2, 1)
    try:
        with pytest.raises(ToolError, match="already exists"):
            kafka.create(t, 2, 1)
        kafka.send(t, "k", '{"a": "مرحبا"}')
        kafka.send(t, "", "plain $HOME `x`")
        m = kafka.messages(t, 10, "oldest")
        assert {(x["key"], x["value"]) for x in m} == {("k", '{"a": "مرحبا"}'), (None, "plain $HOME `x`")}
        assert next(x for x in kafka.topics() if x["name"] == t)["messages"] == 2
    finally:
        kafka.delete(t)
    kafka.groups()


def test_hbase():
    t = "bdc_test"
    hbase.create(t, ["info"])
    try:
        for i in range(5):
            hbase.put(t, f"r{i}", "info:name", f"Ahmed 'x' {i} مرحبا")
        p = hbase.scan(t, limit=2)
        assert [r["key"] for r in p["rows"]] == ["r0", "r1"] and p["next"] == "r2"
        assert p["rows"][0]["cells"][0]["value"] == "Ahmed 'x' 0 مرحبا"
        assert [r["key"] for r in hbase.scan(t, "r2")["rows"]] == ["r2", "r3", "r4"]
    finally:
        hbase.call("drop", t)
    assert t not in [x["name"] for x in hbase.tables()]


def test_influx_and_airflow():
    assert isinstance(dashboards.buckets(), list)
    with pytest.raises(ToolError, match="undefined identifier"):
        dashboards.flux("bad")
    assert all(d["id"] for d in compute.airflow())
