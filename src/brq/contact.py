"""Contact sheets: a grid of thumbnails from a folder of images (Pillow) or from a video (ffmpeg, optional)."""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

EXTS = {".png", ".jpg", ".jpeg"}


def sheet_from_images(files, out, cols=6, width=320):
    files = sorted(files)
    if not files:
        raise FileNotFoundError("no images")
    thumbs = []
    for f in files:
        with Image.open(f) as im:
            im = im.convert("RGB")
            thumbs.append(im.resize((width, max(1, round(im.height * width / im.width)))))
    h = max(t.height for t in thumbs)
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * width, rows * h), (20, 20, 20))
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * width, (i // cols) * h))
    sheet.save(out)
    return str(out)


def sheet_from_folder(folder, out, cols=6, width=320, max_images=96):
    fs = [p for p in Path(folder).iterdir() if p.suffix.lower() in EXTS]
    if len(fs) > max_images:  # thin out evenly instead of making a huge image
        fs = sorted(fs)[:: math.ceil(len(fs) / max_images)]
    return sheet_from_images(fs, out, cols, width)


def sheet_from_video(video, out, step_s=0.5, cols=6, width=320, max_images=48):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found on PATH (needed only for video input)")
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", f"fps={1 / step_s:.5f}",
                        "-frames:v", str(max_images), str(Path(td) / "f%05d.png")], check=True)
        return sheet_from_folder(td, out, cols, width, max_images)
