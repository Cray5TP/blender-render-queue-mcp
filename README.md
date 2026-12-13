# blender-render-queue-mcp

**A render queue and QA desk for Blender that your coding agent can drive over MCP: queue renders, watch progress, check overlap reports and review contact sheets, without ever being able to delete anything.**

Works with Claude Code, Claude Desktop and any MCP client (stdio).

## Install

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

## Tools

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

## Run the queue (Blender side)

The MCP server only edits queue files. The worker consumes them:

```
brq-worker --blender "/path/to/blender"        # loops, polls every 5 s
brq-worker --once                              # run a single job and exit
```

For each job the worker runs `blender -b <project>/<blend> --python <pkg>/blender/<task>.py -- --out <dir> <args>`.

- `render` writes `frames/<name>/f####.png`. Args: `--start N --end N --device cpu|gpu --samples N --percent N` (anything omitted keeps the scene's own setting).
- `qa` samples frames and writes `qa/<name>/report.json` with mesh pairs whose BVH trees intersect. Args: `--step 0.25 --ignore floor ground`. It does not modify the scene.

The scripts are plain files under `src/brq/blender/`; copy them if you want to run them by hand.

## Queue file format

`<queue dir>/queue.txt` (and `hold.txt`): one job per line, four tab-separated fields:

```
name<TAB>blend path relative to the project<TAB>task<TAB>args
shot-01	scenes/a.blend	render	--start 1 --end 48 --device cpu
```

The worker removes the first line when it starts the job and appends `name<TAB>exit=<code><TAB>time` to `done.txt`. Names are unique across queue and hold.

## Limits

- Queue files are plain text with no locking: if `queue_add` runs at the exact moment the worker pops a job, a line can be lost. Fine for one worker and one agent; do not run several workers on one queue.
- A job that fails is recorded in `done.txt` and not retried. Blender stdout is not captured.
- `render_status` shows only what the worker wrote plus recent frame files, not a per-frame progress bar.
- Contact sheets from video need `ffmpeg`; image folders need only Pillow. Folders with more than 96 images are thinned evenly.
- Tested offline (queue, paths, contact sheet, tool listing). The Blender scripts are small but were not run against every Blender version; try them on a scratch scene first.

## Development

```
pip install -e ".[test]" && pytest
```

MIT License.
