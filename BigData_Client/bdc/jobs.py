"""Long commands: output arrives line by line, no time limit, and they can be stopped."""
import os
import subprocess
import threading
import time
import uuid
from collections import OrderedDict

from . import docker
from .docker import NO_WINDOW, ToolError, text

KEEP_LINES, KEEP_JOBS = 5000, 40
_jobs = OrderedDict()
# writes its own process id first, so that Stop can end everything it started
WRAP = 'echo $$ > "/tmp/.bdc-$0.pid"; exec "$@"'


def kill_inside(container, jid):
    """Ends a command inside a container. Closing docker exec alone would leave it running."""
    script = ('f=/tmp/.bdc-$0.pid; [ -f "$f" ] || exit 0; p=$(cat "$f"); '
              'kill -TERM -"$p" 2>/dev/null || kill -TERM "$p" 2>/dev/null; rm -f "$f"')
    try:
        docker.execute(container, ["sh", "-c", script, jid], 15, check=False, user="0")
    except ToolError:
        pass


def forget_pid(container, jid):
    try:
        docker.execute(container, ["rm", "-f", f"/tmp/.bdc-{jid}.pid"], 15, check=False, user="0")
    except ToolError:
        pass


class Job:
    def __init__(self, title, kind, container=None, argv=None, host_argv=None, cwd=None, env=None, user=None,
                 data=None, on_line=None, finish=None):
        self.id = uuid.uuid4().hex[:12]
        self.title, self.kind, self.container = title, kind, container
        self.lines, self.dropped = [], 0
        self.status, self.result, self.error = "running", None, None
        self.started, self.ended, self.code = time.time(), None, None
        self.on_line, self.finish = on_line, finish
        self.stopped = False
        self.lock = threading.Lock()
        pipes = dict(stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if container:
            args = docker.exec_args(container, ["sh", "-c", WRAP, self.id, *argv], env, user, data is not None)
            self.proc = docker.popen(args, **pipes)
        else:
            try:
                self.proc = subprocess.Popen(host_argv, cwd=cwd, creationflags=NO_WINDOW,
                                             start_new_session=os.name != "nt", **pipes)
            except FileNotFoundError:
                raise ToolError(f"{host_argv[0]} was not found on this computer.")
        _jobs[self.id] = self
        while len(_jobs) > KEEP_JOBS:
            old = next((k for k, j in _jobs.items() if j.status != "running"), None)
            if old is None:
                break
            del _jobs[old]
        if data is not None:
            threading.Thread(target=self._feed, args=(data,), daemon=True).start()
        readers = [threading.Thread(target=self._read, args=(self.proc.stdout, "out"), daemon=True),
                   threading.Thread(target=self._read, args=(self.proc.stderr, "err"), daemon=True)]
        for r in readers:
            r.start()
        threading.Thread(target=self._wait, args=(readers,), daemon=True).start()

    def _feed(self, data):
        try:
            self.proc.stdin.write(data)
            self.proc.stdin.close()
        except OSError:
            pass

    def _read(self, pipe, stream):
        for raw in iter(pipe.readline, b""):
            line = text(raw).rstrip("\r\n")
            if stream == "out" and self.on_line and self.on_line(self, line):
                continue
            self.log(line, stream)

    def log(self, line, stream="out"):
        with self.lock:
            self.lines.append({"s": stream, "t": line[:4000]})
            extra = len(self.lines) - KEEP_LINES
            if extra > 0:
                del self.lines[:extra]
                self.dropped += extra

    def _wait(self, readers):
        self.code = self.proc.wait()
        for r in readers:
            r.join(10)
        try:
            if self.finish:
                self.result = self.finish(self)
        except Exception as e:  # shown on the page, never lost in a thread
            self.error = str(e)
        if self.stopped:
            self.status = "stopped"
        elif self.error or self.code != 0:
            self.status = "failed"
            if not self.error:
                err = "\n".join(l["t"] for l in self.lines if l["s"] == "err")
                out = "\n".join(l["t"] for l in self.lines)
                self.error = docker.explain(docker.last_lines(err) or docker.last_lines(out)
                                            or f"It ended with code {self.code}.")
        else:
            self.status = "done"
        self.ended = time.time()
        if self.container:
            forget_pid(self.container, self.id)

    def stop(self, asked=True):
        if self.status != "running":
            return
        self.stopped = asked
        if self.container:
            kill_inside(self.container, self.id)
        elif os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True,
                           creationflags=NO_WINDOW)
        else:
            os.killpg(self.proc.pid, 15)
        try:
            self.proc.wait(8)
        except subprocess.TimeoutExpired:
            self.proc.kill()

    def view(self, after=0):
        with self.lock:
            start = max(after - self.dropped, 0)
            lines, upto = self.lines[start:], self.dropped + len(self.lines)
        return {**self.brief(), "lines": lines, "next": upto, "error": self.error, "result": self.result}

    def brief(self):
        return {"id": self.id, "title": self.title, "kind": self.kind, "status": self.status,
                "started": self.started, "seconds": round((self.ended or time.time()) - self.started, 1)}


def get(jid):
    if jid not in _jobs:
        raise ToolError("This job is no longer in the list.", 404)
    return _jobs[jid]


def listing():
    return [j.brief() for j in reversed(_jobs.values())]
