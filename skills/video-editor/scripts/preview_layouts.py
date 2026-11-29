#!/usr/bin/env python3
"""Draw the layout options on a frame of the user's OWN footage, so a beginner can pick by looking.

Makes one image with up to 4 panels side by side, each a still of their video with the layout drawn on:
  hybrid       full frame hook, then a panel on the top half and the speaker below
  free-space   cards only in the empty space beside or above the speaker
  split        panel on top the whole time, speaker in the bottom half
  cutaways     full screen scenes with the speaker in a corner bubble
  surface      a blank board or screen in shot becomes the display (needs --surface x,y,w,h)

Uses edit/space.json for the head and free zones when present.

Usage: python3 preview_layouts.py edit/base.mp4 --out edit/look/layouts.jpg
           [--layouts hybrid,free-space,split,cutaways] [--surface 40,520,520,900] [--at 0.3]
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import ensure_dir, probe, run  # noqa: E402

LABELS = {"hybrid": "Hybrid", "free-space": "Free space", "split": "Split screen",
          "cutaways": "Cutaways", "surface": "Board as screen"}


def box(x, y, w, h, color, fill=0.35, t=6):
    return (f"drawbox=x={int(x)}:y={int(y)}:w={int(w)}:h={int(h)}:color={color}@{fill}:t=fill,"
            f"drawbox=x={int(x)}:y={int(y)}:w={int(w)}:h={int(h)}:color={color}@0.95:t={t}")


def label(text, x, y, size):
    return (f"drawtext=text='{text}':x={int(x)}:y={int(y)}:fontsize={size}:fontcolor=white:"
            "box=1:boxcolor=black@0.65:boxborderw=12")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/look/layouts.jpg")
    ap.add_argument("--layouts", default="hybrid,free-space,split,cutaways")
    ap.add_argument("--surface", default=None, help="x,y,w,h of a blank board or screen, in video pixels")
    ap.add_argument("--space", default="edit/space.json")
    ap.add_argument("--at", type=float, default=0.3)
    ap.add_argument("--tile-width", type=int, default=360)
    a = ap.parse_args()

    info = probe(a.video)
    W, H = info["width"], info["height"]
    sp = {}
    if Path(a.space).exists():
        sp = json.loads(Path(a.space).read_text(encoding="utf-8"))
    head = sp.get("head_box") or [int(W * 0.3), int(H * 0.25), int(W * 0.4), int(H * 0.22)]
    zones = sp.get("free_zones", {})
    s = W / 1080
    fs = int(54 * s)

    layouts = [l.strip() for l in a.layouts.split(",") if l.strip()]
    if a.surface and "surface" not in layouts:
        layouts = ["surface"] + layouts[:3]
    out = Path(a.out)
    tmp = ensure_dir(out.parent / "_layout_tiles")
    t = info["duration"] * a.at
    tiles = []
    shown = []
    for name in layouts[:4]:
        f = []
        if name == "hybrid":
            f.append(box(0, 0, W, H / 2, "deepskyblue"))
            f.append(label("graphics panel", 40 * s, H / 4, fs))
            f.append(label("you", 40 * s, H * 0.75, fs))
        elif name == "free-space":
            zs = list(zones.values()) or [[60 * s, 240 * s, W - 120 * s, max(160 * s, head[1] - 280 * s)]]
            for z in zs[:3]:
                f.append(box(*z, "gold"))
            z = zs[0]
            f.append(label("cards here", z[0] + 20 * s, z[1] + 20 * s, fs))
        elif name == "split":
            f.append(box(0, 0, W, H / 2, "mediumpurple"))
            f.append(label("panel all along", 40 * s, H / 4, fs))
        elif name == "cutaways":
            f.append(f"drawbox=x=0:y=0:w={W}:h={H}:color=black@0.75:t=fill")
            f.append(label("full screen scene", 40 * s, H / 2, fs))
            r = int(220 * s)
            f.append(box(W - r - 60 * s, 240 * s, r, r, "white", 0.15))
            f.append(label("you", W - r - 40 * s, 240 * s + r / 2, int(fs * 0.8)))
        elif name == "surface" and a.surface:
            x, y, w, h = [float(v) for v in a.surface.split(",")]
            f.append(box(x, y, w, h, "springgreen"))
            f.append(label("board becomes the screen", x + 20 * s, y + 20 * s, int(fs * 0.8)))
        else:
            continue
        shown.append(name)
        i = len(shown) - 1
        x, y, w, h = head
        f.append(f"drawbox=x={int(x)}:y={int(y)}:w={int(w)}:h={int(h)}:color=red@0.9:t={int(5 * s) or 2}")
        f.append(label(f"{i + 1} {LABELS.get(name, name)}", 30 * s, H - 220 * s, int(fs * 1.1)))
        f.append(f"scale={a.tile_width}:-2")
        p = tmp / f"l{i}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1",
             "-vf", ",".join(f), str(p)])
        tiles.append(p)
    ins = []
    for p in tiles:
        ins += ["-i", str(p)]
    if len(tiles) == 1:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(tiles[0]), str(out)])
    else:
        run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
             f"hstack=inputs={len(tiles)}", "-q:v", "3", str(out)])
    for p in tiles:
        p.unlink()
    tmp.rmdir()
    names = ", ".join(f"{k + 1} {LABELS.get(n, n)}" for k, n in enumerate(shown))
    print(f"wrote {out}: {names} (red box = your head, kept clear). Use the same numbers in the question.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
