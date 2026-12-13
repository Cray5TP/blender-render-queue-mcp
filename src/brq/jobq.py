"""Queue files. One job per line, tab separated: name <TAB> blend <TAB> task <TAB> args.
The MCP side only appends or moves lines between queue and hold; it never deletes a job.
Only the worker removes a line, when it starts that job."""
import os
from pathlib import Path

TASKS = ("render", "qa")


def project_dir() -> Path:
    p = os.environ.get("BRQ_PROJECT_DIR")
    if not p:
        raise RuntimeError("BRQ_PROJECT_DIR is not set")
    return Path(p).resolve()


def queue_dir() -> Path:
    d = Path(os.environ.get("BRQ_QUEUE_DIR") or project_dir() / ".brq").resolve()
    d.mkdir(parents=True, exist_ok=True)
    return d


def inside(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def resolve_in_project(p: str) -> Path:
    """Resolve p (absolute or relative to the project dir); refuse anything outside it."""
    root = project_dir()
    r = (root / p).resolve()  # absolute p replaces root
    if not inside(r, root):
        raise ValueError(f"path is outside BRQ_PROJECT_DIR: {p}")
    return r


def _read(p: Path):
    return [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def _write(p: Path, lines):
    p.write_text("".join(l + "\n" for l in lines), encoding="utf-8", newline="\n")


def files():
    d = queue_dir()
    return d / "queue.txt", d / "hold.txt"


def view():
    q, h = files()
    return {"queue": _read(q), "hold": _read(h)}


def _names(lines):
    return [l.split("\t")[0] for l in lines]


def add(name: str, blend: str, task: str = "render", args: str = "") -> str:
    if not name or not name.replace("-", "").replace("_", "").replace(".", "").isalnum():
        raise ValueError("name must be letters, digits, '-', '_' or '.' only")
    if task not in TASKS:
        raise ValueError(f"task must be one of {TASKS}")
    if any(c in args for c in "\t\r\n"):
        raise ValueError("args must not contain tabs or newlines")
    b = resolve_in_project(blend)
    if b.suffix.lower() != ".blend" or not b.is_file():
        raise ValueError(f"not an existing .blend file: {blend}")
    v = view()
    if name in _names(v["queue"] + v["hold"]):
        raise ValueError("name already exists: " + name)
    line = "\t".join([name, b.relative_to(project_dir()).as_posix(), task, args.strip()])
    q, _ = files()
    with q.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")
    return line


def move(name: str, to_hold: bool):
    """Queue <-> hold. The line is moved, never dropped. Returns the line or None."""
    q, h = files()
    src, dst = (q, h) if to_hold else (h, q)
    lines = _read(src)
    for i, l in enumerate(lines):
        if l.split("\t")[0] == name:
            with dst.open("a", encoding="utf-8", newline="\n") as f:
                f.write(l + "\n")
            _write(src, lines[:i] + lines[i + 1:])
            return l
    return None


def pop():
    """Worker only: take the first queued line off the queue."""
    q, _ = files()
    lines = _read(q)
    if not lines:
        return None
    _write(q, lines[1:])
    return lines[0]
