"""MCP server (stdio). Read-mostly: queue_add / queue_hold only append or move lines; no delete tool."""
import datetime
import json
from pathlib import Path

from . import contact, jobq

IMG = {".png", ".jpg", ".jpeg", ".exr"}


def _stamp(f: Path) -> str:
    return datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def queue_view() -> dict:
    """Show queued and held jobs (one tab-separated line each: name, blend, task, args)."""
    return jobq.view()


def queue_add(name: str, blend: str, task: str = "render", args: str = "") -> str:
    """Append a job. blend must be an existing .blend inside BRQ_PROJECT_DIR. task: render or qa.
    args are passed to the Blender-side script, e.g. "--start 1 --end 48 --device cpu"."""
    return jobq.add(name, blend, task, args)


def queue_hold(name: str, release: bool = False) -> str:
    """Move a job to hold (release=True moves it back to the queue). Lines are never deleted."""
    return jobq.move(name, not release) or "not found: " + name


def render_status(recent: int = 5) -> dict:
    """The job the worker is running now (from running.json) and the newest rendered frames."""
    root = jobq.project_dir()
    rj = jobq.queue_dir() / "running.json"
    running = json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else None
    fr = sorted((p for p in (root / "frames").rglob("*") if p.suffix.lower() in IMG),
                key=lambda p: p.stat().st_mtime, reverse=True)[:recent] if (root / "frames").is_dir() else []
    return dict(running=running, recent_frames=[dict(path=p.relative_to(root).as_posix(), bytes=p.stat().st_size, mtime=_stamp(p)) for p in fr])


def qa_summary(limit: int = 15) -> list:
    """Newest qa/<name>/report.json files, summarised (scalar values kept, lists reduced to their length)."""
    root = jobq.project_dir()
    fs = sorted((root / "qa").glob("*/report.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]
    res = []
    for f in fs:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            s = {k: v if isinstance(v, (int, float, str, bool)) else len(v) if hasattr(v, "__len__") else str(v)
                 for k, v in d.items()} if isinstance(d, dict) else {"type": type(d).__name__}
        except Exception as e:  # a broken report should not hide the others
            s = {"error": str(e)}
        res.append(dict(name=f.parent.name, mtime=_stamp(f), summary=s))
    return res


def previews_today(date: str = "") -> list:
    """Preview videos (previews/*.mp4) modified today, or on YYYY-MM-DD."""
    day = date or datetime.date.today().isoformat()
    root = jobq.project_dir()
    return [dict(path=p.relative_to(root).as_posix(), mb=round(p.stat().st_size / 1e6, 2))
            for p in sorted((root / "previews").glob("*.mp4"))
            if datetime.date.fromtimestamp(p.stat().st_mtime).isoformat() == day]


def contact_sheet(source: str, out: str = "", cols: int = 6, width: int = 320) -> str:
    """Make one PNG grid from a folder of images (Pillow) or a video (needs ffmpeg).
    source and out must be inside BRQ_PROJECT_DIR; out defaults to <source>_sheet.png."""
    src = jobq.resolve_in_project(source)
    if not src.exists():
        raise FileNotFoundError(source)
    dst = jobq.resolve_in_project(out) if out else src.with_name(src.stem + "_sheet.png")
    if not jobq.inside(dst, jobq.project_dir()):
        raise ValueError("output is outside BRQ_PROJECT_DIR")
    dst.parent.mkdir(parents=True, exist_ok=True)
    return (contact.sheet_from_folder if src.is_dir() else contact.sheet_from_video)(src, dst, cols=cols, width=width)


TOOLS = [queue_view, queue_add, queue_hold, render_status, qa_summary, previews_today, contact_sheet]


def build():
    try:
        from mcp.server.mcpserver import MCPServer as Server  # mcp 2.x
    except ImportError:
        from mcp.server.fastmcp import FastMCP as Server  # mcp 1.x
    app = Server("blender-render-queue")
    for fn in TOOLS:
        app.tool()(fn)
    return app


def main():
    build().run()


if __name__ == "__main__":
    main()
