"""HDFS. Names and folders go through the NameNode web API, file contents through its container."""
import json
import posixpath
import re
import subprocess
import time
import uuid
from urllib.parse import quote

import requests

from . import docker, tools
from .docker import ToolError

USER = "root"
TRASH = f"/user/{USER}/.Trash/client"
UPLOADS = "/tmp/.bdc-upload"
BLOCK = 256 * 1024


def clean(path):
    if not isinstance(path, str) or not path.startswith("/"):
        raise ToolError("An HDFS path starts with /.")
    if "\x00" in path:
        raise ToolError("This path has a character that HDFS cannot use.")
    return posixpath.normpath("/" + path.lstrip("/"))


def clean_name(name):
    name = (name or "").strip()
    if not name or name in (".", "..") or "/" in name or ":" in name or "\\" in name:
        raise ToolError("A name cannot be empty or contain / \\ or :")
    return name


def shell_path(path):
    """hdfs dfs reads * ? [ ] { } as patterns. A real file name with them must be escaped."""
    return re.sub(r"([\\*?\[\]{}])", r"\\\1", path)


def api(method, op, path, **params):
    base = tools.url("namenode", 9870, "HDFS")
    try:
        r = requests.request(method, f"{base}/webhdfs/v1{quote(path)}",
                             params={"op": op, "user.name": USER, **params}, timeout=30)
    except requests.RequestException:
        raise ToolError("HDFS does not answer yet. After a start it needs about a minute.", 503)
    if r.ok:
        return r.json() if r.content else {}
    try:
        e = r.json()["RemoteException"]
        kind, message = e["exception"], e["message"].split("\n")[0]
    except (ValueError, KeyError):
        kind, message = "", f"HDFS answered with code {r.status_code}."
    if kind == "FileNotFoundException":
        raise ToolError(f"{path} does not exist in HDFS.", 404)
    if "SafeMode" in kind or "safe mode" in message.lower():
        raise ToolError("HDFS is in safe mode, so nothing can be changed yet. It normally leaves it about a minute "
                        "after starting.", 409)
    raise ToolError(message, 502)


def status(path):
    s = api("GET", "GETFILESTATUS", path)["FileStatus"]
    return entry(s, posixpath.dirname(path), posixpath.basename(path))


def exists(path):
    try:
        return status(path)
    except ToolError as e:
        if e.status == 404:
            return None
        raise


def entry(s, folder, name=None):
    name = s["pathSuffix"] or name or ""
    return {"name": name, "path": posixpath.join(folder, name), "dir": s["type"] == "DIRECTORY", "size": s["length"],
            "owner": s["owner"], "group": s["group"], "permission": s["permission"].zfill(3),
            "modified": s["modificationTime"], "replication": s["replication"], "block": s["blockSize"]}


def listing(path):
    path = clean(path)
    rows = [entry(s, path) for s in api("GET", "LISTSTATUS", path)["FileStatuses"]["FileStatus"]]
    if len(rows) == 1 and not rows[0]["dir"] and rows[0]["path"] == path.rstrip("/") + "/":
        raise ToolError(f"{path} is a file, not a folder.")
    return {"path": path, "items": rows}


def summary(path):
    s = api("GET", "GETCONTENTSUMMARY", clean(path))["ContentSummary"]
    files, size = s["fileCount"], s["length"]
    return {"files": files, "folders": s["directoryCount"], "size": size, "on_disk": s["spaceConsumed"],
            "average": size // files if files else 0,
            # every file costs NameNode memory, so thousands of tiny ones slow HDFS and Spark down
            "small_files": files >= 500 and size / files < 4 * 2**20}


def health():
    base = tools.url("namenode", 9870, "HDFS")
    try:
        b, count = (requests.get(f"{base}/jmx", params={"qry": f"Hadoop:service=NameNode,name={n}"}, timeout=10)
                    .json()["beans"][0] for n in ("NameNodeInfo", "FSNamesystem"))
    except (requests.RequestException, ValueError, LookupError):
        raise ToolError("HDFS does not answer yet. After a start it needs about a minute.", 503)
    return {"total": b.get("Total", 0), "used": b.get("Used", 0), "free": b.get("Free", 0),
            "files": count.get("FilesTotal", 0), "blocks": b.get("TotalBlocks", 0),
            "missing": b.get("NumberOfMissingBlocks", 0), "safemode": bool(b.get("Safemode")),
            "live": len(json.loads(b.get("LiveNodes") or "{}"))}


def mkdir(folder, name):
    path = posixpath.join(clean(folder), clean_name(name))
    if exists(path):
        raise ToolError(f"{path} already exists.", 409)
    api("PUT", "MKDIRS", path)
    return path


def move(src, dst):
    src, dst = clean(src), clean(dst)
    guard(src)
    if src == dst:
        return dst
    if dst.startswith(src + "/"):
        raise ToolError("A folder cannot be moved into itself.")
    if exists(dst):
        raise ToolError(f"{dst} already exists.", 409)
    if not api("PUT", "RENAME", src, destination=dst).get("boolean"):
        raise ToolError(f"HDFS did not move {src}. Check that the destination folder exists.", 409)
    return dst


def guard(path):
    if path == "/" or TRASH == path or TRASH.startswith(path + "/"):
        raise ToolError(f"{path} cannot be moved or deleted here.")


def set_access(path, permission=None, owner=None, group=None):
    path = clean(path)
    if permission:
        if not re.fullmatch(r"[0-7]{3,4}", permission):
            raise ToolError("A permission is three or four digits from 0 to 7, for example 755.")
        api("PUT", "SETPERMISSION", path, permission=permission)
    who = {k: v for k, v in (("owner", owner), ("group", group)) if v}
    if who:
        api("PUT", "SETOWNER", path, **who)


# ---------- trash: <trash>/<time>-<depth>/<original path> ----------

def trash(path):
    path = clean(path)
    guard(path)
    if path.startswith(TRASH + "/"):
        raise ToolError("This is already in the trash.")
    if not exists(path):
        raise ToolError(f"{path} does not exist in HDFS.", 404)
    depth = path.count("/")
    target = f"{TRASH}/{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:4]}-{depth}{path}"
    api("PUT", "MKDIRS", posixpath.dirname(target))
    if not api("PUT", "RENAME", path, destination=target).get("boolean"):
        raise ToolError(f"HDFS did not move {path} to the trash. Nothing was deleted.", 502)
    return target


def trash_list():
    if not exists(TRASH):
        return []
    rows = []
    for box in listing(TRASH)["items"]:
        m = re.fullmatch(r"(\d{8}-\d{6})-[0-9a-f]{4}-(\d+)", box["name"])
        if not m:
            continue
        here, item = box["path"], None
        for _ in range(int(m[2])):
            inside = listing(here)["items"]
            if not inside:
                item = None
                break
            item = inside[0]
            here = item["path"]
        if item:
            rows.append({**item, "box": box["name"], "original": here[len(box["path"]):],
                         "deleted": time.mktime(time.strptime(m[1], "%Y%m%d-%H%M%S")) * 1000})
    return sorted(rows, key=lambda r: r["box"], reverse=True)


def box_path(box):
    if not re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{4}-\d+", box or ""):
        raise ToolError("This is not an item in the trash.")
    return f"{TRASH}/{box}"


def restore(box):
    where = box_path(box)
    item = next((r for r in trash_list() if r["box"] == box), None)
    if not item:
        raise ToolError("This item is no longer in the trash.", 404)
    if exists(item["original"]):
        raise ToolError(f"{item['original']} exists again. Rename or move it first, then restore.", 409)
    api("PUT", "MKDIRS", posixpath.dirname(item["original"]))
    if not api("PUT", "RENAME", item["path"], destination=item["original"]).get("boolean"):
        raise ToolError("HDFS did not restore this item. It is still in the trash.", 502)
    api("DELETE", "DELETE", where, recursive="true")
    return item["original"]


def erase(box=None):
    """Deletes for good, and only inside this client's own trash folder."""
    api("DELETE", "DELETE", box_path(box) if box else TRASH, recursive="true")


# ---------- file contents ----------

def cat(path, how="-cat"):
    c = tools.need("namenode", "HDFS")
    return docker.popen(docker.exec_args(c, ["hdfs", "dfs", how, shell_path(path)], {"HADOOP_USER_NAME": USER}),
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def preview(path, size=65536):
    path = clean(path)
    s = status(path)
    if s["dir"]:
        raise ToolError(f"{path} is a folder.")
    size = max(1, min(int(size), 2**20))
    if s["size"] == 0:
        return {**s, "text": "", "binary": False, "more": False}
    c = tools.need("namenode", "HDFS")
    # -text also opens .gz and SequenceFiles
    script = 'hdfs dfs -text "$1" | head -c "$2"'
    code, out, err = docker.run(docker.exec_args(c, ["bash", "-c", script, "_", shell_path(path), str(size + 1)],
                                                 {"HADOOP_USER_NAME": USER}), 60)
    if not out:
        raise ToolError(docker.explain(docker.last_lines(err)) or "HDFS returned nothing for this file.", 502)
    binary = b"\x00" in out[:4096] or out[:4] in (b"PAR1", b"ORC\x01")
    return {**s, "binary": binary, "more": len(out) > size,
            "text": "" if binary else out[:size].decode("utf-8", "replace")}


def download(path):
    """(name, size, chunks). The first chunk is read here, so an error is an error and not a broken file."""
    path = clean(path)
    s = status(path)
    if s["dir"]:
        raise ToolError("Download works for files. Open the folder and choose a file.")
    p = cat(path)
    first = p.stdout.read(BLOCK)
    if not first and s["size"]:
        raise ToolError(docker.explain(docker.last_lines(docker.text(p.stderr.read()))), 502)

    def chunks():
        try:
            part = first
            while part:
                yield part
                part = p.stdout.read(BLOCK)
        finally:
            p.stdout.close()
            p.kill() if p.poll() is None else None
            p.wait()
    return s["name"], s["size"], chunks()


def upload(folder, name, stream, size, overwrite=False):
    """Writes to a temporary file, checks the size, then gives it the final name."""
    target = posixpath.join(clean(folder), clean_name(name))
    old = exists(target)
    if old and (old["dir"] or not overwrite):
        raise ToolError(f"{target} already exists.", 409, exists=True, dir=old["dir"])
    if size is None:
        raise ToolError("The browser did not say how large the file is.")
    c = tools.need("namenode", "HDFS")
    api("PUT", "MKDIRS", UPLOADS)
    temp = f"{UPLOADS}/{uuid.uuid4().hex}"
    # with one DataNode, asking for the usual three copies only leaves blocks marked as incomplete
    copies = max(1, min(health()["live"], 3))
    p = docker.popen(docker.exec_args(c, ["hdfs", "dfs", "-D", f"dfs.replication={copies}", "-put", "-", temp], {"HADOOP_USER_NAME": USER}, stdin=True),
                     stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        try:
            while True:
                part = stream.read(BLOCK)
                if not part:
                    break
                p.stdin.write(part)
        except BrokenPipeError:
            pass  # the message is in stderr
        finally:
            try:
                p.stdin.close()
            except OSError:
                pass
            err = docker.text(p.stderr.read())
            code = p.wait()
        if code != 0:
            raise ToolError(docker.explain(docker.last_lines(err)) or "HDFS did not accept the file.", 502)
        got = status(temp)["size"]
        if got != size:
            raise ToolError(f"Only {got} of {size} bytes arrived, so nothing was saved. Try again.", 502)
        replaced = trash(target) if old else None
        if not api("PUT", "RENAME", temp, destination=target).get("boolean"):
            raise ToolError("HDFS did not give the file its name." +
                            (" The old file is in the trash." if replaced else ""), 502)
        return {"path": target, "replaced": bool(replaced)}
    except BaseException:
        try:
            api("DELETE", "DELETE", temp)
        except ToolError:
            pass
        raise
