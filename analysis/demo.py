"""Real end-to-end run: builds a tiny Blender scene, queues 4 jobs through the MCP server (stdio), lets the worker run
them, then reads status / QA / contact sheets back over MCP. Writes results.json and the demo images next to this file.
    BRQ_BLENDER=/path/to/blender python analysis/demo.py [--keep DIR]
Everything runs at low resolution (480x270, 16 samples) and at below-normal CPU priority."""
import asyncio
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLENDER = os.environ.get("BRQ_BLENDER") or "blender"
SHOTS = {"shot-a": (1, 8), "shot-b": (19, 26), "shot-c": (37, 44)}  # shot-b covers the overlap


def low_priority():
    if os.name == "nt":  # children (blender, the MCP server) inherit it
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def say(msg):
    print(msg, flush=True)


async def main(proj: Path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    env = dict(os.environ, BRQ_PROJECT_DIR=str(proj))
    params = StdioServerParameters(command=sys.executable, args=["-c", "from brq.server import main; main()"], env=env)
    res = {"blender": subprocess.run([BLENDER, "--version"], capture_output=True, text=True).stdout.splitlines()[0],
           "machine": platform.platform(), "cpu_count": os.cpu_count(), "date": time.strftime("%Y-%m-%d"),
           "settings": "480x270, Cycles CPU, 16 samples, BELOW_NORMAL priority", "jobs": []}

    async def call(s, tool, **kw):
        t = time.perf_counter()
        r = await s.call_tool(tool, kw)
        dt = time.perf_counter() - t
        txt = "".join(c.text for c in r.content if getattr(c, "text", None))
        if getattr(r, "is_error", getattr(r, "isError", False)):
            raise RuntimeError(f"{tool}: {txt}")
        return txt, dt

    async with stdio_client(params) as (rd, wr), ClientSession(rd, wr) as s:
        await s.initialize()
        say("MCP tools: " + ", ".join(t.name for t in (await s.list_tools()).tools))
        for name, (a, b) in SHOTS.items():
            txt, _ = await call(s, "queue_add", name=name, blend="demo.blend", task="render", args=f"--start {a} --end {b} --device cpu")
        await call(s, "queue_add", name="qa-all", blend="demo.blend", task="qa", args="--step 0.25 --ignore Floor")
        q = json.loads((await call(s, "queue_view"))[0])
        res["jobs_queued"] = len(q["queue"])
        say(f"queued {res['jobs_queued']} jobs")
        polled = None
        for i in range(res["jobs_queued"]):
            t0 = time.perf_counter()
            w = subprocess.Popen([sys.executable, "-m", "brq.worker", "--once", "--blender", BLENDER], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while w.poll() is None:  # poll render_status while the worker runs
                await asyncio.sleep(1.0)
                st = json.loads((await call(s, "render_status", recent=2))[0])
                if st["running"] and polled is None:
                    polled = st
            wall = time.perf_counter() - t0
            name = q["queue"][i].split("\t")[0]
            job = {"name": name, "task": q["queue"][i].split("\t")[2], "wall_s": round(wall, 1), "exit": w.returncode}
            if name in SHOTS:
                fs = sorted((proj / "frames" / name).glob("f*.png"))
                job["frames"] = len(fs)
                job["s_per_frame_wall"] = round(wall / max(1, len(fs)), 2)  # includes Blender start-up
                if len(fs) > 1:  # steady state: time between first and last frame files
                    job["s_per_frame_steady"] = round((fs[-1].stat().st_mtime - fs[0].stat().st_mtime) / (len(fs) - 1), 2)
            res["jobs"].append(job)
            say(f"{name}: exit={w.returncode} {wall:.1f}s" + (f" {job['frames']} frames" if "frames" in job else ""))
        res["render_status_while_running"] = polled
        qa, dt = await call(s, "qa_summary")
        res["qa_summary_ms"] = round(dt * 1000)
        res["qa_summary"] = json.loads(qa)
        rep = json.loads((proj / "qa" / "qa-all" / "report.json").read_text(encoding="utf-8"))
        res["qa_report"] = rep
        say(f"qa: ok={rep['ok']} objects={rep['objects']} overlaps={[(o['a'], o['b'], o['frames']) for o in rep['overlaps']]}")
        sheets = []
        for name in SHOTS:
            _, dt = await call(s, "contact_sheet", source=f"frames/{name}", out=f"sheets/{name}.png", cols=8, width=240)
            sheets.append(round(dt, 3))
            say(f"contact_sheet {name}: {dt:.2f}s")
        res["contact_sheet_s"] = sheets
    res["frames_rendered"] = sum(j.get("frames", 0) for j in res["jobs"])
    res["render_wall_s_total"] = round(sum(j["wall_s"] for j in res["jobs"] if j["task"] == "render"), 1)
    res["time_per_frame_wall_s"] = round(res["render_wall_s_total"] / res["frames_rendered"], 2)
    return res


if __name__ == "__main__":
    low_priority()
    keep = Path(sys.argv[sys.argv.index("--keep") + 1]) if "--keep" in sys.argv else None
    with tempfile.TemporaryDirectory() as td:
        proj = keep or Path(td)
        proj.mkdir(parents=True, exist_ok=True)
        subprocess.run([BLENDER, "-b", "--python", str(HERE / "make_scene.py"), "--", str(proj / "demo.blend")], check=True, capture_output=True)
        out = asyncio.run(main(proj))
        (HERE / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        for n in SHOTS:
            (HERE.parent / "assets" / f"sheet-{n}.png").write_bytes((proj / "sheets" / f"{n}.png").read_bytes())
        say(f"frames={out['frames_rendered']} wall/frame={out['time_per_frame_wall_s']}s")
