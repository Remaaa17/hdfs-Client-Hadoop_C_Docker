"""Kafka through its own command line tools, inside the broker's container."""
import re

from . import tools
from . import docker
from .docker import ToolError
from .jobs import Job

SEP = "\x01"
# Apache images have kafka-topics.sh in /opt/kafka/bin, Confluent images have kafka-topics on the path
K = ('k(){ t=$1; shift; if command -v kafka-$t >/dev/null 2>&1; then kafka-$t "$@"; '
     'else /opt/kafka/bin/kafka-$t.sh "$@"; fi; }; B="--bootstrap-server localhost:9092"; ')
ENV = {"KAFKA_HEAP_OPTS": "-Xmx256M", "KAFKA_JMX_OPTS": " ", "JMX_PORT": ""}
PRINT = ("--property print.timestamp=true --property print.partition=true --property print.offset=true "
         "--property print.key=true --property key.separator=\"$(printf '\\001')\"")
LINE = re.compile(r"^(CreateTime|LogAppendTime|NoTimestampType):(-?\d+)\x01Partition:(\d+)\x01Offset:(\d+)\x01", re.S)


def sh(script, *args, timeout=60, data=None):
    return docker.execute(tools.need("kafka", "Kafka"), ["sh", "-c", K + script, "_", *args], timeout, data=data, env=ENV)


def topic_name(t):
    if not re.fullmatch(r"[A-Za-z0-9._\-]{1,249}", t or "") or t in (".", ".."):
        raise ToolError("A topic name uses letters, digits, . _ and -.")
    return t


def topics():
    out = {}
    for line in sh("k topics $B --describe").splitlines():
        f = dict(p.split(": ", 1) for p in line.strip().split("\t") if ": " in p)
        if "PartitionCount" in f:
            out[f["Topic"]] = {"name": f["Topic"], "partitions": int(f["PartitionCount"]),
                               "replication": int(f["ReplicationFactor"]), "configs": f.get("Configs", "").strip(),
                               "messages": 0, "layout": []}
        elif "Partition" in f and f.get("Topic") in out:
            replicas, isr = f.get("Replicas", "").split(","), f.get("Isr", "").split(",")
            out[f["Topic"]]["layout"].append({"partition": int(f["Partition"]), "leader": f.get("Leader"),
                                              "replicas": replicas, "isr": isr, "behind": len(isr) < len(replicas)})
    begin, end = offsets(-2), offsets(-1)
    for t in out.values():
        for p in t["layout"]:
            k = (t["name"], p["partition"])
            p["begin"], p["end"] = begin.get(k, 0), end.get(k, 0)
        t["messages"] = sum(p["end"] - p["begin"] for p in t["layout"])
        t["internal"] = t["name"].startswith("__")
    return sorted(out.values(), key=lambda t: (t["internal"], t["name"]))


def offsets(time, topic=None):
    """{(topic, partition): offset}. time -2 is the first message still kept, -1 the end."""
    out = {}
    script = 'k get-offsets $B --time "$1"' + (' --topic "$2"' if topic else "")
    for line in sh(script, str(time), *([topic] if topic else [])).splitlines():
        t, _, rest = line.strip().rpartition(":")
        t, _, part = t.rpartition(":")
        if t and part.isdigit() and rest.isdigit():
            out[t, int(part)] = int(rest)
    return out


def parse(out):
    rows = []
    for line in out.split("\n"):
        m = LINE.match(line)
        if m:
            key, _, value = line[m.end():].partition(SEP)
            rows.append({"time": int(m[2]), "partition": int(m[3]), "offset": int(m[4]),
                         "key": None if key == "null" else key, "value": value})
        elif rows and line:
            rows[-1]["value"] += "\n" + line  # the message itself has more than one line
    return rows


def messages(topic, count=20, where="latest", partition=None, offset=None):
    """Reads without joining a consumer group, so no group's position changes."""
    topic, count = topic_name(topic), max(1, min(int(count), 500))
    begin, end = offsets(-2, topic), offsets(-1, topic)
    if not end:
        raise ToolError(f"There is no topic named {topic}.", 404)
    jobs = []
    for (_, p), last in sorted(end.items()):
        first = begin.get((topic, p), 0)
        if partition is not None and p != int(partition):
            continue
        start = max(first, last - count) if where == "latest" else first
        if where == "offset" and offset is not None:
            start = max(first, int(offset))
        n = min(count, last - start)
        if n > 0:
            jobs.append(f"{p}:{start}:{n}")
    if not jobs:
        return []
    # three at a time at most: every reader is a separate Java program
    script = ('d=$(mktemp -d); t=$1; shift; i=0; for j in "$@"; do p=${j%%:*}; r=${j#*:}; '
              f'k console-consumer $B --topic "$t" --partition $p --offset ${{r%%:*}} --max-messages ${{r#*:}} '
              f'--timeout-ms 15000 {PRINT} > $d/$p 2>$d/$p.err & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait; '
              'for f in $d/*; do case $f in *.err) ;; *) cat $f;; esac; done; '
              'ls -l $d >/dev/null; cat $d/*.err >&2; rm -rf $d')
    rows = parse(sh(script, topic, *jobs, timeout=120))
    rows.sort(key=lambda r: (r["time"], r["partition"], r["offset"]), reverse=where == "latest")
    return rows[:count]


def tail(topic):
    c = tools.need("kafka", "Kafka")
    return Job(f"Live messages: {topic_name(topic)}", "Kafka", c,
               ["sh", "-c", K + f'k console-consumer $B --topic "$1" {PRINT}', "_", topic], env=ENV)


def send(topic, key, value):
    if not value:
        raise ToolError("Write a message first.")
    if "\n" in value or "\n" in (key or ""):
        raise ToolError("Write the message on one line. Kafka's tool sends one message per line.")
    if key:
        sh('k console-producer $B --topic "$1" --property parse.key=true --property key.separator="$(printf \'\\001\')"',
           topic_name(topic), data=(key + SEP + value + "\n").encode())
    else:
        sh('k console-producer $B --topic "$1"', topic_name(topic), data=(value + "\n").encode())


def create(topic, partitions, replication):
    sh('k topics $B --create --topic "$1" --partitions "$2" --replication-factor "$3"', topic_name(topic),
       str(int(partitions)), str(int(replication)))


def grow(topic, partitions):
    sh('k topics $B --alter --topic "$1" --partitions "$2"', topic_name(topic), str(int(partitions)))


def delete(topic):
    if topic.startswith("__"):
        raise ToolError("Kafka needs this topic for itself.")
    sh('k topics $B --delete --topic "$1"', topic_name(topic))


def groups():
    out = {}
    for line in sh("k consumer-groups $B --describe --all-groups").splitlines():
        f = line.split()
        if len(f) < 6 or f[0] == "GROUP" or not f[2].isdigit():
            continue
        g = out.setdefault(f[0], {"name": f[0], "lag": 0, "active": False, "parts": []})
        lag = int(f[5]) if f[5].isdigit() else None
        active = len(f) > 6 and f[6] != "-"
        g["parts"].append({"topic": f[1], "partition": int(f[2]), "current": None if f[3] == "-" else int(f[3]),
                           "end": None if f[4] == "-" else int(f[4]), "lag": lag})
        g["lag"] += lag or 0
        g["active"] |= active
    return sorted(out.values(), key=lambda g: g["name"])
