"""A real terminal inside a container. Docker gives no terminal to a pipe, so one is made inside the container."""
import json
import subprocess
import threading
import uuid

from . import docker
from .docker import ToolError

# each hdfs command starts a new Java; these options make short commands start faster
FAST = "-XX:TieredStopAtLevel=1 -XX:+UseSerialGC"
START = r'''
echo $$ > /tmp/.bdc-$0.pid
s=sh; command -v bash >/dev/null 2>&1 && s=bash
export TERM=xterm-256color BDC_SHELL="$s" HADOOP_CLIENT_OPTS="${HADOOP_CLIENT_OPTS:-$3}"
# without this, Hadoop mixes its own INFO lines with the answer
export HADOOP_ROOT_LOGGER="${HADOOP_ROOT_LOGGER:-WARN,console}"
in="stty sane rows $1 cols $2; tty > /tmp/.bdc-$0.tty; echo \$\$ > /tmp/.bdc-$0.shell; exec $s"
if command -v script >/dev/null 2>&1; then printf '\001full\n'; exec script -q -c "$in" /dev/null
elif command -v python3 >/dev/null 2>&1; then printf '\001full\n'; exec python3 -c 'import pty,sys; pty.spawn(["sh","-c",sys.argv[1]])' "$in"
else printf '\001basic\n'; exec $s -i 2>&1
fi'''
RESIZE = 'stty -F "$(cat /tmp/.bdc-$0.tty)" rows $1 cols $2 2>/dev/null'
# a shell that gets HUP passes it on to the programs it started; then the outer program is ended too
CLOSE = ('p=$(cat /tmp/.bdc-$0.shell 2>/dev/null) && kill -HUP "$p" 2>/dev/null && kill -CONT "$p" 2>/dev/null; sleep 0.3; '
         'p=$(cat /tmp/.bdc-$0.pid 2>/dev/null) && { kill -HUP -"$p" || kill -HUP "$p"; } 2>/dev/null; rm -f /tmp/.bdc-$0.*')
INTERRUPT = 'pkill -INT -P "$(cat /tmp/.bdc-$0.pid)"'


def size(value, default, top):
    try:
        return str(max(2, min(int(value), top)))
    except (TypeError, ValueError):
        return str(default)


def serve(ws, container, rows, cols):
    c = docker.containers().get(container)
    if not c or not c["running"]:
        raise ToolError(f"{container} is not running.")
    tid = uuid.uuid4().hex[:12]
    p = docker.popen(docker.exec_args(container, ["sh", "-c", START, tid, size(rows, 30, 500), size(cols, 100, 1000), FAST],
                                      stdin=True),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    left = threading.Event()

    def pump():
        try:
            while True:
                part = p.stdout.read1(65536)
                if not part or left.is_set():
                    break
                ws.send(part)
        except Exception:  # the page was closed
            pass
        if not left.is_set():
            try:
                ws.close()
            except Exception:
                pass

    threading.Thread(target=pump, daemon=True).start()
    try:
        while True:
            m = json.loads(ws.receive())
            if "in" in m:
                p.stdin.write(m["in"].encode())
                p.stdin.flush()
            elif "resize" in m:
                r, k = m["resize"]
                docker.execute(container, ["sh", "-c", RESIZE, tid, size(r, 30, 500), size(k, 100, 1000)], 10, check=False)
            elif m.get("interrupt"):
                docker.execute(container, ["sh", "-c", INTERRUPT, tid], 10, check=False)
    except OSError:
        pass
    finally:
        left.set()
        try:
            docker.execute(container, ["sh", "-c", CLOSE, tid], 15, check=False)
        except ToolError:
            pass
        try:
            p.stdin.close()
        except OSError:
            pass
        try:
            p.wait(3)
        except subprocess.TimeoutExpired:
            p.kill()
