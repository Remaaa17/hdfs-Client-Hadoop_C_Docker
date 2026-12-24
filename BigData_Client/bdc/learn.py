"""The HDFS lessons. A check looks at HDFS itself, so it does not matter if the student used the terminal or the GUI."""
import io
import json
from pathlib import Path

from . import hdfs
from .docker import ToolError

BOOK = json.loads(Path(__file__).with_name("lessons.json").read_text(encoding="utf-8"))
STEPS = {s["id"]: s for lesson in BOOK["lessons"] for s in lesson["steps"]}
STUDENTS = b"id,name,city,grade\n1,Mona,Cairo,91\n2,Omar,Giza,78\n3,Sara,Aswan,85\n"


def check(step):
    """{"ok", "message"}. The message says what is still missing, not how to do it."""
    rule = (STEPS.get(step) or {}).get("check")
    if not rule:
        raise ToolError("This step has nothing to check.", 404)
    (kind, want), = rule.items()
    path, *want = [want] if isinstance(want, str) else want
    item = hdfs.exists(path)
    if kind == "missing":
        return answer(not item, f"{path} is still there.")
    if not item:
        return answer(False, f"{path} does not exist yet.")
    if kind == "dir":
        return answer(item["dir"], f"{path} is a file, not a folder.")
    if kind == "file":
        return answer(not item["dir"], f"{path} is a folder, not a file.")
    if kind == "contains":
        return answer(not item["dir"] and want[0] in hdfs.preview(path)["text"], f"{path} does not contain {want[0]} yet.")
    if kind == "permission":
        return answer(item["permission"] == want[0], f"The permission of {path} is {item['permission']}, not {want[0]}.")
    if kind == "owner":
        return answer([item["owner"], item["group"]] == want, f"{path} belongs to {item['owner']}:{item['group']}.")
    if kind == "copies":
        return answer(item["replication"] == want[0], f"{path} is set to {item['replication']}, not {want[0]}.")
    raise ToolError("Unknown check.", 500)


def answer(good, problem):
    return {"ok": bool(good), "message": "Correct." if good else problem}


def prepare():
    """The files the later lessons need. Leaves everything that already exists as it is."""
    made = []
    for folder, name in (("/", "practice"), ("/practice", "data"), ("/practice/data", "2026")):
        path = f"{folder.rstrip('/')}/{name}"
        if not hdfs.exists(path):
            made.append(hdfs.mkdir(folder, name))
    if not hdfs.exists("/practice/data/students.csv"):
        made.append(hdfs.upload("/practice/data", "students.csv", io.BytesIO(STUDENTS), len(STUDENTS))["path"])
    return made
