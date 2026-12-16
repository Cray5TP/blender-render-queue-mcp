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

KO = "--ko" in sys.argv  # Korean twin (reuses the English panels, no demo re-run): python analysis/before_after.py --ko
W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    if KO:  # Noto Sans KR 가변 글꼴(기본이 Thin이라 굵기 지정), 없으면 아래 폴백
        try:
            f = ImageFont.truetype("C:/Windows/Fonts/NotoSansKR-VF.ttf", size)
            f.set_variation_by_name("Bold" if bold else "Regular")
            return f
        except OSError:
            pass
    if KO:  # Hangul-capable system font (Windows: Malgun Gothic)
        for n in ("malgunbd.ttf" if bold else "malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"):
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                pass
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
    for k, (im, label, cap, col) in enumerate(zip(ims, (("이전", "이후") if KO else ("Before", "After")), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 44 if KO else 62)), font=_font(19), fill=DIM, spacing=6)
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


def main_ko():
    """Same panels as the English image (cropped out of it), Korean labels and captions."""
    en = Image.open(ROOT / "assets" / "before-after.png").convert("RGB")
    pw, ph = (W - 3 * PAD) // 2, en.height - PAD - 70 - 120
    panels = [en.crop((PAD + k * (pw + PAD), PAD + 70, PAD + k * (pw + PAD) + pw, PAD + 70 + ph)) for k in (0, 1)]
    left = panels[0]  # the listing image has one English line at its bottom: repaint it in Korean
    sc, ox = (pw - 24) / 760, 12
    oy = (ph - round(330 * sc)) // 2
    d = ImageDraw.Draw(left)
    d.rectangle((ox, oy + int(296 * sc), ox + pw - 24, oy + round(330 * sc)), fill=(30, 30, 33))
    d.text((ox + 20 * sc, oy + 297 * sc), "파일 24개. 어느 것에 겹침이 있을까요?", font=_font(14), fill=(239, 120, 70))
    canvas = Image.new("RGB", (W, en.height), BG)
    d = ImageDraw.Draw(canvas)
    caps = ("원본 대기열 출력: 흩어진 PNG가 든 폴더 3개, 어느 프레임에 문제가 있는지 알려 주는 것이 없어요",
            "shot-b의 contact_sheet() + qa_summary: ok=False, Pillar와 Ball이 프레임 [19, 25, 31]에서 겹쳐요")
    for k, (im, label, cap, col) in enumerate(zip(panels, ("이전", "이후"), caps, ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        canvas.paste(im, (x, PAD + 70))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 44)), font=_font(19), fill=DIM, spacing=6)
    canvas.save(ROOT / "assets" / "before-after.ko.png")


def main():
    if KO:
        return main_ko()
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
