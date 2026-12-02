"""Manage a running TWO board from a terminal or local AI agent."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from uuid import uuid4

STATES = ("focus", "todo", "done")
KINDS = ("work", "admin", "event", "check", "project")

def read(board):
    with urlopen(board + "/tasks", timeout=5) as response:
        return json.load(response), response.headers["ETag"]

def persist(board, tasks, version):
    request = Request(board + "/tasks", json.dumps(tasks).encode(), method="PUT",
                      headers={"Origin": board, "Content-Type": "application/json", "If-Match": version})
    with urlopen(request, timeout=5) as response:
        return json.load(response)

def write_json(path, value):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.replace(path)

def projects(root):
    path = Path(__file__).with_name("proyectos.json")
    existing = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else []
    previous = {entry.get("path"): entry for entry in existing}
    for folder in sorted(Path(root).resolve().iterdir()):
        if not folder.is_dir() or folder.name.startswith(".") or (folder / ".git").is_file():
            continue
        entry = previous.get(str(folder), {})
        branches, current, worktrees = [], "", 0
        if (folder / ".git").is_dir():
            def git(*args):
                result = subprocess.run(["git", "-C", str(folder), *args], capture_output=True,
                                        encoding="utf-8", errors="replace", timeout=10)
                return result.stdout.strip() if result.returncode == 0 else ""
            branches = git("for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()
            current = git("branch", "--show-current")
            worktrees = sum(line.startswith("worktree ") for line in git("worktree", "list", "--porcelain").splitlines())
        previous[str(folder)] = {**entry, "name": folder.name, "path": str(folder),
                                 "type": "Repositorio Git" if branches else "Carpeta",
                                 "branches": branches, "current": current, "worktrees": worktrees}
    remote_only = [entry for entry in existing if not entry.get("path")]
    write_json(path, [entry for key, entry in previous.items() if key] + remote_only)

def copy_cover(source):
    source = Path(source).resolve(strict=True)
    suffix = source.suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".webp"} or source.stat().st_size > 15_000_000:
        raise ValueError("Choose a PNG, JPG or WebP under 15 MB.")
    name = hashlib.sha256(source.read_bytes()).hexdigest()[:16] + suffix
    directory = Path(__file__).with_name("covers")
    directory.mkdir(exist_ok=True)
    shutil.copyfile(source, directory / name)
    return "/covers/" + name

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=49369)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("list")
    add = actions.add_parser("add")
    add.add_argument("title")
    edit = actions.add_parser("edit")
    edit.add_argument("id")
    edit.add_argument("--title")
    for item in (add, edit):
        item.add_argument("--status", choices=STATES)
        item.add_argument("--kind", choices=KINDS)
        for key in ("area", "notes", "due", "time", "link", "cover"):
            item.add_argument("--" + key)
    obsidian = actions.add_parser("obsidian")
    obsidian.add_argument("vault", help="Obsidian vault name or ID")
    obsidian.add_argument("--note")
    scan = actions.add_parser("scan")
    scan.add_argument("folder", help="Root containing your project folders; Git is needed for branches")
    cover = actions.add_parser("copy-cover")
    cover.add_argument("file")
    args = parser.parse_args()
    if args.action == "scan":
        projects(args.folder)
        return
    if args.action == "copy-cover":
        print(copy_cover(args.file))
        return
    if args.action == "obsidian":
        uri = "obsidian://open?vault=" + quote(args.vault, safe="")
        if args.note:
            uri += "&file=" + quote(args.note, safe="")
        config = Path(__file__).with_name("settings.json")
        settings = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
        settings["obsidian"] = uri
        staging = config.with_suffix(".tmp")
        staging.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        staging.replace(config)
        print(uri)
        return
    board = f"http://127.0.0.1:{args.port}"
    try:
        tasks, version = read(board)
        if args.action == "list":
            print(json.dumps(tasks, ensure_ascii=False, indent=2))
            return
        fields = {key: value for key, value in vars(args).items()
                  if key not in {"port", "action", "id"} and value is not None}
        if args.action == "add":
            item = {"id": uuid4().hex, "status": "todo", "kind": "work", **fields}
            tasks.append(item)
        else:
            item = next((task for task in tasks if task["id"] == args.id), None)
            if item is None:
                parser.error("Unknown task ID")
            item.update(fields)
        persist(board, tasks, version)
        print(json.dumps(item, ensure_ascii=False))
    except HTTPError as exc:
        parser.exit(1, "The board changed, retry the operation.\n" if exc.code == 409 else f"Board rejected the request ({exc.code}).\n")
    except URLError:
        parser.exit(1, "Start TWO first.\n")

if __name__ == "__main__":
    main()
