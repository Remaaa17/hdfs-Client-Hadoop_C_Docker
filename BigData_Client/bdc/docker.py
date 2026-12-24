"""Everything that talks to the docker command. It never creates or removes containers."""
import json
import os
import subprocess
import threading
import time

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class ToolError(Exception):
    """A problem the person can act on. The text is shown on the page."""

    def __init__(self, message, status=400, **extra):
        super().__init__(message)
        self.status, self.extra = status, extra


def text(data):
    return data.decode("utf-8", "replace") if isinstance(data, bytes) else data


def explain(err):
    """Turns docker's own error into something a person can act on."""
    low = err.lower()
    if any(s in low for s in ("cannot connect to the docker", "error during connect", "failed to connect to the docker",
                              "docker daemon is not running", "pipe/docker")):
        return "Docker is not running. Open Docker Desktop, wait until it says running, then try again."
    if "is not running" in low:
        return "This container is stopped. Start it on the Containers page."
    if "port is already allocated" in low or "ports are not available" in low:
        return "Another program or container already uses the same port. Stop it first. Docker said: " + err.strip()
    return err.strip()


def popen(args, **kw):
    try:
        return subprocess.Popen(["docker", *args], creationflags=NO_WINDOW, **kw)
    except FileNotFoundError:
        raise ToolError("Docker was not found. Install Docker Desktop, then start this client again.", 503)


def run(args, timeout=30, data=None):
    """Runs docker and waits. Returns (code, stdout bytes, stderr text)."""
    p = popen(args, stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        out, err = p.communicate(data, timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill()
        p.communicate()
        raise ToolError(f"No answer after {timeout} seconds. The tool may still be starting; try again in a minute.", 504)
    return p.returncode, out, text(err)


def exec_args(container, argv, env=None, user=None, stdin=False):
    args = ["exec"]
    if stdin:
        args.append("-i")
    if user:
        args += ["-u", user]
    # without this, Java in the containers turns Arabic and other letters into question marks
    for k, v in {"LC_ALL": "C.UTF-8", **(env or {})}.items():
        args += ["-e", f"{k}={v}"]
    return [*args, container, *argv]


def execute(container, argv, timeout=60, data=None, env=None, user=None, check=True):
    """Runs a command inside a container. Returns stdout as text."""
    code, out, err = run(exec_args(container, argv, env, user, data is not None), timeout, data)
    if check and code != 0:
        raise ToolError(explain(last_lines(err) or last_lines(text(out)) or f"The command ended with code {code}."), 502)
    return text(out)


def last_lines(s, n=6):
    """The useful end of a Java style error: no stack trace, no INFO lines."""
    keep = [l for l in s.splitlines()
            if l.strip() and not l.lstrip().startswith("at ") and " INFO " not in l and " WARN " not in l
            and not l.startswith(("SLF4J", "Picked up", "WARNING"))]
    return "\n".join(keep[-n:])


# ---------- containers ----------

_cache = {"until": 0.0, "value": None}
_lock = threading.Lock()


def forget():
    _cache["until"] = 0.0


def containers():
    """All containers by name, running or not. Remembered for two seconds, or longer when Docker is slow."""
    with _lock:
        if _cache["value"] is not None and time.monotonic() < _cache["until"]:
            return _cache["value"]
        start = time.monotonic()
        code, out, err = run(["ps", "-aq"], 60)
        if code != 0:
            raise ToolError(explain(err), 503)
        found, ids = {}, text(out).split()
        if ids:
            code, out, err = run(["inspect", *ids], 60)
            # a container removed between the two calls gives code 1 with the others still listed
            for c in json.loads(text(out) or "[]"):
                item = describe(c)
                found[item["name"]] = item
        now = time.monotonic()
        _cache.update(until=now + min(30, max(2, 2 * (now - start))), value=found)
        return found


def describe(c):
    state, ports = c["State"], {}
    bound = (c.get("NetworkSettings") or {}).get("Ports") or {}
    planned = (c.get("HostConfig") or {}).get("PortBindings") or {}
    for source in (planned, bound):
        for inner, host in source.items():
            if host:
                ports[int(inner.split("/")[0])] = int(host[0].get("HostPort") or 0)
    labels = (c.get("Config") or {}).get("Labels") or {}
    return {
        "name": c["Name"].lstrip("/"),
        "image": (c.get("Config") or {}).get("Image", ""),
        "running": bool(state.get("Running")),
        "status": state.get("Status", ""),
        "health": (state.get("Health") or {}).get("Status"),
        "started": state.get("StartedAt"),
        "exit_code": state.get("ExitCode"),
        "ports": ports,
        "project": labels.get("com.docker.compose.project"),
    }


def change(name, action):
    if action not in ("start", "stop", "restart"):
        raise ToolError("Unknown action.")
    if name not in containers():
        raise ToolError(f"There is no container named {name}.", 404)
    code, _, err = run([action, name], 90)
    forget()
    if code != 0:
        raise ToolError(explain(err), 502)


def logs(name, lines=300):
    if name not in containers():
        raise ToolError(f"There is no container named {name}.", 404)
    p = popen(["logs", "--tail", str(int(lines)), name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        return text(p.communicate(timeout=20)[0])
    except subprocess.TimeoutExpired:
        p.kill()
        p.communicate()
        raise ToolError("Docker did not return the log in 20 seconds.", 504)


def stats():
    code, out, err = run(["stats", "--no-stream", "--format", "{{json .}}"], 40)
    if code != 0:
        raise ToolError(explain(err), 503)
    rows = {}
    for line in text(out).splitlines():
        if line.strip():
            s = json.loads(line)
            used, _, limit = s["MemUsage"].partition(" / ")
            rows[s["Name"]] = {"cpu": s["CPUPerc"], "memory": to_bytes(used), "limit": to_bytes(limit)}
    return rows


def to_bytes(s):
    units = {"B": 1, "KiB": 2**10, "MiB": 2**20, "GiB": 2**30, "TiB": 2**40, "kB": 1e3, "MB": 1e6, "GB": 1e9}
    for u in sorted(units, key=len, reverse=True):
        if s.strip().endswith(u):
            try:
                return int(float(s.strip()[: -len(u)]) * units[u])
            except ValueError:
                return 0
    return 0
