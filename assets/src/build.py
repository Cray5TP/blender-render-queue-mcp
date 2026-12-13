"""Builds data.js and term.js from the REAL run (analysis/results.json, analysis/demo_output.txt). python build.py"""
import json, pathlib
HERE = pathlib.Path(__file__).parent
A = HERE.parent.parent / "analysis"
R = json.loads((A / "results.json").read_text(encoding="utf-8"))
(HERE / "data.js").write_text("const D=" + json.dumps(R) + ";", encoding="utf-8")
out = (A / "demo_output.txt").read_text(encoding="utf-8").strip("\n")
L = [["cmd", "export BRQ_BLENDER=/path/to/blender"], ["cmd", "time python analysis/demo.py"], ["out", out]]
(HERE / "term.js").write_text("const L=" + json.dumps(L) + ";", encoding="utf-8")
# split the real shot-b contact sheet into its 8 tiles for flow.html
from PIL import Image
im = Image.open(HERE.parent / "sheet-shot-b.png"); w = im.width // 8
for i in range(8):
    im.crop((i * w, 0, (i + 1) * w, im.height)).save(HERE.parent / f"sheet-shot-b-{i}.png")
