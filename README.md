<p align="center"><img src="assets/hero.png" alt="Queue the render, let QA find the overlap. 1 of 1 deliberate overlap caught, 0 false alarms." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-4_passing-00a888?style=flat-square" alt="4 tests passing">
  <img src="https://img.shields.io/badge/Blender-5.2.4_tested-e76624?style=flat-square" alt="Blender 5.2.4 tested">
  <img src="https://img.shields.io/badge/MCP-stdio-d28e05?style=flat-square" alt="MCP stdio">
</p>

<h1 align="center">🎬 1 of 1 deliberate overlap caught, 0 false alarms,<br>24 frames rendered through the queue in 18 seconds.</h1>

<h3 align="center">A render queue and QA desk for Blender that your coding agent drives over MCP: queue renders, watch progress, check overlap reports, review contact sheets, and never be able to delete anything.<br>Measured end to end on Blender 5.2.4 with a small demo scene.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🧯 1 of 1</h2><b>planted overlap found, nothing else flagged</b><br><sub>Pillar x Ball in frames 19, 25, 31; 3 objects, 9 sampled frames</sub></td>
<td align="center" width="33%"><h2>⏱️ 0.34-0.41 s</h2><b>per frame, start-up excluded</b><br><sub>0.76 s per frame including Blender start-up; 480x270, 16 samples</sub></td>
<td align="center" width="33%"><h2>🖼️ ~50 ms</h2><b>per 8-frame contact sheet</b><br><sub>measured as the full MCP <code>contact_sheet</code> call</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Three contact sheets from the real run, one containing the clipped ball, and the QA report" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="Four jobs queued over MCP, rendered by the worker, QA reports the overlap" width="88%"></p>

## 🌱 New here?

Rendering means turning a 3D scene into pictures, and long renders are often lined up one after another. If you ask an AI coding assistant to manage that, it can lose track of what is running, queue the same shot twice, or never notice that two objects pass through each other. This project gives the assistant a simple list of jobs, a helper that runs them in Blender, a checker that spots objects overlapping, and picture grids to review the frames. It is also built so the assistant can never delete your files. It is for people who let an AI assistant run Blender renders for them. The headline "1 of 1" means we hid one overlap on purpose (a ball sinking into a pillar), and the checker found exactly that one and raised nothing else.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the queue's raw output, three folders of loose frames. Right: `contact_sheet` of one shot plus the `qa_summary` result for the deliberate overlap. Both come from a real run: `BRQ_BLENDER=<blender> python analysis/before_after.py`.

## 🤔 Why

When an agent renders for you, three things go wrong: it queues the same shot twice, it loses track of what is running, and it cannot tell you that two objects intersect without opening Blender. This server gives it a text-file queue, a worker, a mesh-overlap checker and contact sheets, and takes away the one dangerous verb: there is no delete tool, and every path must stay inside one project folder.

| Tool | What it does |
|---|---|
| `queue_view` / `queue_add` / `queue_hold` | see, append and pause jobs (lines are moved, never deleted) |
| `render_status` | the running job and the newest frames |
| `qa_summary` | newest overlap reports, reduced to scalars |
| `contact_sheet` | one PNG grid from a frame folder or a video |
| `previews_today` | preview videos from today |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="python analysis/demo.py: queue, render, QA and contact sheets with real output" width="88%"></p>

```
pip install blender-render-queue-mcp      # or: pip install -e .
```

Claude Code:

```
claude mcp add brq -e BRQ_PROJECT_DIR=/path/to/project -- brq-mcp
```

Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "brq": {
      "command": "brq-mcp",
      "env": { "BRQ_PROJECT_DIR": "/path/to/project" }
    }
  }
}
```

| Variable | Meaning |
|---|---|
| `BRQ_PROJECT_DIR` | Required. Root folder holding your `.blend` files and outputs. Everything the server reads or writes must be inside it. |
| `BRQ_QUEUE_DIR` | Optional. Where `queue.txt`, `hold.txt`, `done.txt`, `running.json` live. Default `<project>/.brq`. |

## 📊 Results

One real end-to-end run on 2026-12-13: Windows 11, 32 logical CPUs, Blender 5.2.4 LTS, everything at below-normal priority. `python analysis/demo.py` builds a three-object scene (floor, pillar, crate and a red ball rolling through the pillar), starts `brq-mcp` over stdio, queues 3 render jobs and 1 QA job with `queue_add`, runs the worker once per job, then reads the results back with `render_status`, `qa_summary` and `contact_sheet`. The numbers are in `analysis/results.json`; the console output is in `analysis/demo_output.txt`.

| Measure | Value |
|---|--:|
| jobs queued / finished with exit 0 | 4 / 4 |
| frames rendered (3 shots x 8, 480x270, Cycles CPU, 16 samples) | 24 |
| time per frame, from frame-file timestamps | 0.34-0.41 s |
| time per frame including Blender start-up | 0.76 s |
| QA job (9 sampled frames, 3 objects) | 3.0 s |
| overlaps reported / planted | 1 / 1 (Pillar x Ball, frames 19, 25, 31) |
| `contact_sheet` call, 8 frames | 44-65 ms |
| whole script, 4 jobs + readback | 27.7 s |

- **The QA run is the check on the QA.** The ball only intersects the pillar around frame 25; the crate is clear. The report lists exactly that pair and nothing else.
- **Start-up dominates tiny jobs.** Each job launches a new Blender: a render job took 6.1 s wall for 8 frames at 0.34-0.41 s each (about 3 s of pure rendering), the rest is start-up and loading. For many short jobs, give each job more frames.
- **Job wall times are rounded to about a second** because the demo polls `render_status` once per second while the worker runs.

**How to read the numbers:** for the QA check, "1 / 1 planted overlap found, 0 false alarms" is the best possible result: it found the real problem and stayed quiet about the clean parts. Time per frame (0.34 to 0.41 s) is lower-is-better but only describes this tiny 480x270 demo scene, so a real production frame will take far longer. The per-frame time is smaller than the 0.76 s figure because the second one also counts the time to start Blender each time, which is why many very short jobs feel slow. The contact sheet at about 50 ms is instant for a human.

<table><tr>
<td width="50%"><img src="assets/sheet-shot-b.png" alt="Fig. 1"><br><sub><b>Fig. 1</b> Real contact sheet of shot-b (frames 19-26): the ball sinks into the pillar, QA flags frames 19, 25, 31.</sub></td>
<td width="50%"><img src="assets/sheet-shot-a.png" alt="Fig. 2"><br><sub><b>Fig. 2</b> shot-a (frames 1-8): clear, no overlap reported.</sub></td>
</tr><tr>
<td><img src="assets/sheet-shot-c.png" alt="Fig. 3"><br><sub><b>Fig. 3</b> shot-c (frames 37-44): the ball passes behind the crate in the camera view but does not intersect it.</sub></td>
<td><img src="assets/results.png" alt="Fig. 4"><br><sub><b>Fig. 4</b> Sheets, QA report and per-job timings from <code>analysis/results.json</code>.</sub></td>
</tr></table>

## ⚙️ How it works

The MCP server only edits queue files. The worker consumes them:

```
brq-worker --blender "/path/to/blender"        # loops, polls every 5 s
brq-worker --once                              # run a single job and exit
```

For each job the worker runs `blender -b <project>/<blend> --python <pkg>/blender/<task>.py -- --out <dir> <args>`.

- `render` writes `frames/<name>/f####.png`. Args: `--start N --end N --device cpu|gpu --samples N --percent N` (anything omitted keeps the scene's own setting).
- `qa` samples frames and writes `qa/<name>/report.json` with mesh pairs whose BVH trees intersect. Args: `--step 0.25 --ignore floor ground`. It does not modify the scene.

The scripts are plain files under `src/brq/blender/`; copy them if you want to run them by hand.

### Queue file format

`<queue dir>/queue.txt` (and `hold.txt`): one job per line, four tab-separated fields:

```
name<TAB>blend path relative to the project<TAB>task<TAB>args
shot-01	scenes/a.blend	render	--start 1 --end 48 --device cpu
```

The worker removes the first line when it starts the job and appends `name<TAB>exit=<code><TAB>time` to `done.txt`. Names are unique across queue and hold.

## 🧰 Tools

| Tool | What it does |
|---|---|
| `queue_view` | Show queued and held jobs. |
| `queue_add(name, blend, task="render", args="")` | Append a job. `blend` must be an existing `.blend` inside the project dir. `task` is `render` or `qa`. |
| `queue_hold(name, release=False)` | Move a job to hold, or back to the queue with `release=true`. Lines are moved, never deleted. |
| `render_status(recent=5)` | The job the worker is running now plus the newest files under `frames/`. |
| `qa_summary(limit=15)` | Summarise the newest `qa/<name>/report.json` files. |
| `previews_today(date="")` | List `previews/*.mp4` modified today (or on a given `YYYY-MM-DD`). |
| `contact_sheet(source, out="", cols=6, width=320)` | One PNG grid from a folder of images (Pillow) or from a video (needs `ffmpeg` on PATH). |

There is deliberately no delete tool.

## ⚠️ Limits

- Queue files are plain text with no locking: if `queue_add` runs at the exact moment the worker pops a job, a line can be lost. Fine for one worker and one agent; do not run several workers on one queue.
- A job that fails is recorded in `done.txt` and not retried. Blender stdout is not captured.
- `render_status` shows only what the worker wrote plus recent frame files, not a per-frame progress bar.
- Contact sheets from video need `ffmpeg`; image folders need only Pillow. Folders with more than 96 images are thinned evenly.
- The overlap check compares mesh surfaces (BVH intersection), so one object fully inside another without touching surfaces is not reported. It samples every `--step` seconds, so a brief touch between samples can be missed.
- Tested on Blender 5.2.4 only, with a small synthetic scene; the numbers above say nothing about heavy production scenes. Try the scripts on a scratch scene first.
- Fixed while measuring: an earlier `qa.py` built each BVH in object space, which reported every pair of meshes as overlapping at every frame. It now transforms to world space.

## 🛠️ Development

```
pip install -e ".[test]" && pytest
BRQ_BLENDER=/path/to/blender python analysis/demo.py     # reproduces the Results table
```

## 📖 Words used here

- **Render / frame / shot:** rendering turns a 3D scene into pictures. A frame is one picture, and a shot is a run of frames from one camera view.
- **Render queue / worker:** a queue is a to-do list of render jobs; the worker is the program that takes jobs from it one by one and runs them.
- **Blender / `.blend` / Cycles:** a free 3D program, its project file type, and its realistic renderer.
- **Sample / CPU / GPU:** samples are the number of tries per pixel (more is cleaner and slower). CPU is the main processor and GPU the graphics card.
- **MCP (Model Context Protocol) / stdio:** a standard way for an AI assistant to use outside tools. stdio means the assistant talks to the tool through the program's text input and output, so no network is needed.
- **Agent / coding agent:** an AI assistant that takes actions on your computer, such as Claude Code or Claude Desktop.
- **QA (quality assurance):** an automatic check for mistakes.
- **Overlap / intersect:** two objects that pass through each other when they should not.
- **BVH tree:** a data structure that makes it fast to test whether two 3D shapes touch.
- **Object space / world space:** coordinates measured from the object itself or from the whole scene. Comparing objects in the wrong one gave false overlaps earlier.
- **Contact sheet:** many frames arranged in one grid picture so you can review them at a glance.
- **Scalars:** plain single numbers, used so the report stays short.
- **Priority (below normal):** the computer is told that this job is less urgent, so the PC stays usable while it renders.
- **Exit code 0:** a program's way of saying "finished without errors".
- **Logical CPUs:** the number of processing threads the computer can run at once.
- **Environment variable:** a named setting such as `BRQ_PROJECT_DIR` that you set outside the program.
- **PATH:** the list of folders where the computer looks for programs such as `ffmpeg`.
- **ffmpeg / Pillow:** ffmpeg reads video files; Pillow is a Python picture library.
- **Locking:** a way to stop two programs from editing the same file at once. This tool has none (see Limits).
- **Tab-separated / JSON / PNG / mp4:** a text layout with tab characters between fields, a data text file, and picture and video file types.
- **ms / s:** milliseconds (a thousandth of a second) and seconds.
- **MIT:** a licence that lets you use and change the code freely.

## ⭐ If this helped

A star helps others find it. Bug reports from other Blender versions are especially welcome.

## 📄 License

MIT
