"""Before/after for the render queue: 24 loose frame files vs one contact sheet plus the QA summary.

  BRQ_BLENDER=/path/to/blender python analysis/before_after.py        (runs analysis/demo.py, ~30 s, CPU)
  python analysis/before_after.py --project DIR                        (reuse a finished demo project)
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, ("Before", "After"), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from brq.contact import sheet_from_folder  # noqa: E402


def listing(project):
    """What you get without the tool: every frame is a separate file in its own folder."""
    img = Image.new("RGB", (760, 330), (30, 30, 33))
    d = ImageDraw.Draw(img)
    mono = ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSansMono.ttf"), 15)
    for c, folder in enumerate(sorted((project / "frames").iterdir())):
        x = 20 + c * 245
        d.text((x, 14), f"frames/{folder.name}/", font=mono, fill=(120, 190, 255))
        for i, f in enumerate(sorted(folder.glob("f*.png"))):
            d.text((x, 44 + i * 33), f.name, font=mono, fill=(220, 220, 224))
    d.text((20, 300), "24 files. Which one has the clipping?", font=mono, fill=(239, 120, 70))
    return img


def main():
    a = sys.argv[1:]
    if "--project" in a:
        project = Path(a[a.index("--project") + 1])
    else:
        project = Path(tempfile.mkdtemp())
        subprocess.run([sys.executable, str(ROOT / "analysis" / "demo.py"), "--keep", str(project)], check=True)
    rep = json.loads((project / "qa" / "qa-all" / "report.json").read_text(encoding="utf-8"))
    ov = rep["overlaps"][0]
    sheet = project / "sheet.png"
    sheet_from_folder(project / "frames" / "shot-b", sheet, cols=4, width=240)
    compose(listing(project), Image.open(sheet),
            "Raw queue output: three folders of loose PNGs, nothing says which frame has a problem",
            f"contact_sheet() of shot-b + qa_summary: ok={rep['ok']}, {ov['a']} and {ov['b']} overlap at frames {ov['frames']}",
            ROOT / "assets" / "before-after.png")


if __name__ == "__main__":
    main()
