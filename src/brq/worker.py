"""Consumer: pops jobs off the queue and runs `blender -b file.blend --python <script> -- <args>`.
    brq-worker [--once] [--blender blender] [--poll 5]"""
import argparse
import datetime
import json
import shlex
import subprocess
import time
from pathlib import Path

from . import jobq

SCRIPTS = Path(__file__).parent / "blender"


def run_job(line: str, blender: str) -> int:
    name, blend, task, args = (line.split("\t") + [""] * 4)[:4]
    root, qd = jobq.project_dir(), jobq.queue_dir()
    out = root / ("frames" if task == "render" else "qa") / name
    out.mkdir(parents=True, exist_ok=True)
    cmd = [blender, "-b", str(root / blend), "--python", str(SCRIPTS / f"{task}.py"), "--", "--out", str(out), *shlex.split(args)]
    rj = qd / "running.json"
    proc = subprocess.Popen(cmd)
    rj.write_text(json.dumps(dict(name=name, task=task, blend=blend, pid=proc.pid, started=datetime.datetime.now().isoformat(timespec="seconds"))), encoding="utf-8")
    code = proc.wait()
    rj.unlink(missing_ok=True)
    with (qd / "done.txt").open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{name}\texit={code}\t{datetime.datetime.now().isoformat(timespec='seconds')}\n")
    return code


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--once", action="store_true", help="run one job and exit")
    ap.add_argument("--blender", default="blender")
    ap.add_argument("--poll", type=float, default=5)
    a = ap.parse_args()
    while True:
        line = jobq.pop()
        if line:
            run_job(line, a.blender)
            if a.once:
                return
        elif a.once:
            return
        else:
            time.sleep(a.poll)


if __name__ == "__main__":
    main()
