#!/usr/bin/env python3
"""Measure where the person is and where graphics can go, in OUTPUT pixels.

Samples the video every --step seconds and finds the person (MediaPipe segmentation when installed,
otherwise an OpenCV face detector plus a body estimate). Writes space.json:
  head_box     [x, y, w, h]  union of head positions plus a margin: graphics never enter it
  person_box   [x, y, w, h]  where the body usually is (5 percent occupancy or more)
  free_zones   {"top": [x,y,w,h], "left": [...], "right": [...]}  largest empty rectangles inside the
               platform safe zone, per side
and space.jpg: a frame with those boxes drawn, to look at.

Usage: python3 space.py edit/base.mp4 --out edit/space.json [--platform reels] [--step 0.5]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from _common import SAFE_ZONES, die, probe, save_json  # noqa: E402

GRID_W = 108   # analysis grid width; 1 cell = W/108 pixels


def largest_rect(free):
    """Largest all True rectangle in a boolean grid (histogram method). Returns (x, y, w, h) in cells."""
    h, w = free.shape
    heights = np.zeros(w, dtype=int)
    best = (0, 0, 0, 0, 0)
    for y in range(h):
        heights = np.where(free[y], heights + 1, 0)
        stack = []
        for x in range(w + 1):
            cur = heights[x] if x < w else 0
            start = x
            while stack and stack[-1][1] >= cur:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best[0]:
                    best = (area, sx, y - sh + 1, x - sx, sh)
                start = sx
            stack.append((start, cur))
    return best[1:] if best[0] else None


def read_frames(path, step, W, H, gw, gh):
    import cv2
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    every = max(1, int(round(step * fps)))
    idxs = list(range(0, max(total, 1), every))[:240]
    for i in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, frame = cap.read()
        if ok:
            yield i / fps, frame
    cap.release()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/space.json")
    ap.add_argument("--platform", choices=sorted(SAFE_ZONES), default="reels")
    ap.add_argument("--step", type=float, default=0.5)
    ap.add_argument("--margin", type=float, default=0.03, help="head margin as a fraction of width")
    a = ap.parse_args()
    try:
        import cv2
    except ImportError:
        die("pip install opencv-python-headless (and mediapipe for best results)")
    from _seg import Segmenter, available

    info = probe(a.video)
    W, H = info["width"], info["height"]
    gw = GRID_W
    gh = int(round(H * gw / W))
    seg = None
    method = "opencv-face"
    if available():
        try:
            seg = Segmenter()
            method = "mediapipe-segmentation"
        except Exception as e:
            print(f"segmentation unavailable ({e}); using face detection", file=sys.stderr)
    face_cascade = None
    if seg is None:
        cascade = Path(getattr(cv2, "data", None).haarcascades if hasattr(cv2, "data") else "") / \
            "haarcascade_frontalface_default.xml"
        face_cascade = cv2.CascadeClassifier(str(cascade)) if cascade.exists() else None
        if face_cascade is None or face_cascade.empty():
            die("no person detector available: pip install mediapipe (recommended)")

    occ = np.zeros((gh, gw), dtype=np.float32)
    head_occ = np.zeros((gh, gw), dtype=np.float32)
    n = 0
    sample = None
    for t, frame in read_frames(a.video, a.step, W, H, gw, gh):
        if sample is None or abs(t - info["duration"] / 3) < a.step:
            sample = frame.copy()
        if seg is not None:
            small = cv2.resize(frame, (256, int(256 * H / W)))
            person, head = seg(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
            occ += cv2.resize((person > 0.5).astype(np.float32), (gw, gh), interpolation=cv2.INTER_AREA)
            head_occ += cv2.resize((head > 0.5).astype(np.float32), (gw, gh), interpolation=cv2.INTER_AREA)
        else:
            gray = cv2.cvtColor(cv2.resize(frame, (W // 4, H // 4)), cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(30, 30))
            m = np.zeros((gh, gw), np.float32)
            hm = np.zeros((gh, gw), np.float32)
            for (x, y, w, h) in faces[:1]:
                fx, fy, fw, fh = [v * 4 * gw / W for v in (x, y, w, h)]
                # head = face grown for hair; body = a trapezoid below, about 3 face widths wide
                hx0, hy0 = int(fx - 0.25 * fw), int(fy - 0.45 * fh)
                hx1, hy1 = int(fx + 1.25 * fw), int(fy + 1.15 * fh)
                hm[max(hy0, 0):hy1, max(hx0, 0):hx1] = 1
                bx0, bx1 = int(fx - 1.0 * fw), int(fx + 2.0 * fw)
                m[max(hy0, 0):, max(bx0, 0):bx1] = 1
            occ += m
            head_occ += hm
        n += 1
    if seg is not None:
        seg.close()
    if n == 0:
        die("could not read frames")
    occ /= n
    head_occ /= n
    cell = W / gw

    def bbox(mask):
        ys, xs = np.where(mask)
        if len(xs) == 0:
            return None
        return [int(xs.min() * cell), int(ys.min() * cell), int((xs.max() + 1 - xs.min()) * cell),
                int((ys.max() + 1 - ys.min()) * cell)]

    person_box = bbox(occ > 0.05)
    head_box = bbox(head_occ > 0.03)
    if head_box:
        mg = int(a.margin * W)
        x, y, w, h = head_box
        head_box = [max(0, x - mg), max(0, y - mg), min(W, w + 2 * mg), min(H, h + 2 * mg)]

    # Free space: not occupied (dilated by the margin), inside the safe zone.
    ref = {"youtube": 1920}.get(a.platform, 1080)
    s = W / ref
    zx0, zy0, zx1, zy1 = [int(v * s) for v in SAFE_ZONES[a.platform]]
    taken = occ > 0.02
    dil = max(1, int(a.margin * gw))
    taken = cv2.dilate(taken.astype(np.uint8), np.ones((2 * dil + 1, 2 * dil + 1), np.uint8)) > 0
    free = ~taken
    zone = np.zeros_like(free)
    zone[int(zy0 / cell):int(zy1 / cell), int(zx0 / cell):int(zx1 / cell)] = True
    free &= zone

    zones = {}
    if person_box:
        px, py, pw, ph = [int(v / cell) for v in person_box]
        regions = {
            "top": (slice(0, max(py, 0)), slice(0, gw)),
            "left": (slice(0, gh), slice(0, max(px, 0))),
            "right": (slice(0, gh), slice(min(px + pw, gw), gw)),
        }
    else:
        regions = {"all": (slice(0, gh), slice(0, gw))}
    for name, (ys, xs) in regions.items():
        sub = np.zeros_like(free)
        sub[ys, xs] = free[ys, xs]
        r = largest_rect(sub)
        if r and r[2] * r[3] * cell * cell > 0.01 * W * H:
            zones[name] = [int(r[0] * cell), int(r[1] * cell), int(r[2] * cell), int(r[3] * cell)]

    data = {"video": a.video, "size": [W, H], "method": method, "frames_sampled": n,
            "platform": a.platform, "safe_zone": [zx0, zy0, zx1, zy1],
            "head_box": head_box, "person_box": person_box, "free_zones": zones}
    save_json(data, a.out)

    if sample is not None:
        img = sample.copy()
        cv2.rectangle(img, (zx0, zy0), (zx1, zy1), (0, 255, 0), 4)
        for box, col, label in [(person_box, (255, 160, 0), "person"), (head_box, (0, 0, 255), "head")]:
            if box:
                x, y, w, h = box
                cv2.rectangle(img, (x, y), (x + w, y + h), col, 5)
                cv2.putText(img, label, (x + 8, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 1.3, col, 3)
        for name, (x, y, w, h) in zones.items():
            cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 255), 4)
            cv2.putText(img, f"free {name} {w}x{h}", (x + 8, y + h - 14), cv2.FONT_HERSHEY_SIMPLEX, 1.1,
                        (255, 0, 255), 3)
        cv2.imwrite(str(Path(a.out).with_suffix(".jpg")), img)

    print(f"{method}, {n} frames: head {head_box}, person {person_box}")
    for k, v in zones.items():
        print(f"  free {k}: x {v[0]} y {v[1]} w {v[2]} h {v[3]}")
    print(f"wrote {a.out} and {Path(a.out).with_suffix('.jpg')} (look at it)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
