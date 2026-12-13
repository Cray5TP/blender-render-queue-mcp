import asyncio

import pytest
from PIL import Image

from brq import jobq, server


@pytest.fixture
def proj(tmp_path, monkeypatch):
    monkeypatch.setenv("BRQ_PROJECT_DIR", str(tmp_path / "proj"))
    monkeypatch.setenv("BRQ_QUEUE_DIR", str(tmp_path / "q"))
    p = tmp_path / "proj"
    (p / "scenes").mkdir(parents=True)
    (p / "scenes" / "a.blend").write_bytes(b"x")
    return p


def test_queue_round_trip(proj):
    line = server.queue_add("shot-01", "scenes/a.blend", "render", "--start 1 --end 8")
    assert line.split("\t") == ["shot-01", "scenes/a.blend", "render", "--start 1 --end 8"]
    assert server.queue_view() == {"queue": [line], "hold": []}
    assert server.queue_hold("shot-01") == line
    assert server.queue_view() == {"queue": [], "hold": [line]}
    with pytest.raises(ValueError):  # duplicate name also checks hold
        server.queue_add("shot-01", "scenes/a.blend")
    server.queue_hold("shot-01", release=True)
    assert server.queue_view()["queue"] == [line]
    assert jobq.pop() == line and jobq.pop() is None
    assert server.queue_hold("nope").startswith("not found")


def test_path_validation(proj, tmp_path):
    outside = tmp_path / "evil.blend"
    outside.write_bytes(b"x")
    for bad in (str(outside), "../evil.blend", "scenes/missing.blend", "scenes"):
        with pytest.raises(ValueError):
            server.queue_add("j", bad)
    (proj / "scenes" / "n.txt").write_text("x")
    with pytest.raises(ValueError):
        server.queue_add("j", "scenes/n.txt")
    with pytest.raises(ValueError):
        server.queue_add("bad name", "scenes/a.blend")
    with pytest.raises(ValueError):
        server.queue_add("j", "scenes/a.blend", args="a\tb")
    assert server.queue_view()["queue"] == []


def test_contact_sheet(proj):
    d = proj / "frames" / "s"
    d.mkdir(parents=True)
    for i in range(5):
        Image.new("RGB", (64, 36), (i * 40, 0, 0)).save(d / f"f{i}.png")
    out = server.contact_sheet("frames/s", cols=3, width=32)
    im = Image.open(out)
    assert im.size == (96, 2 * 18)
    with pytest.raises(ValueError):
        server.contact_sheet("frames/s", out="../x.png")
    assert [f["path"] for f in server.render_status()["recent_frames"]][0].startswith("frames/s")


def test_server_lists_tools(proj):
    tools = asyncio.run(server.build().list_tools())
    assert {t.name for t in tools} == {f.__name__ for f in server.TOOLS}
