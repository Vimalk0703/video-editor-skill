#!/usr/bin/env python3
"""Person matte for putting the speaker IN FRONT of graphics (hands pass over cards on a board).

MediaPipe selfie multiclass segmentation per frame, upsampled, edge refined with a guided filter when
opencv-contrib is installed (else a soft blur), then contrast shaped. Written as a grayscale H.264
video the same size, fps and length as the input. compose.py --matte uses it.

Do NOT build a matte by differencing against a median background plate: the speaker is in the plate and
glare moves, so it adds blobs.

Usage: python3 matte.py edit/base.mp4 --out edit/matte.mp4 [--lo 0.15 --hi 0.85] [--preview-at 5.0]
Speed: about 4 to 8 frames per second on a laptop CPU; run it in the background for long videos.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, need, probe  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/matte.mp4")
    ap.add_argument("--lo", type=float, default=0.15)
    ap.add_argument("--hi", type=float, default=0.85)
    ap.add_argument("--work-width", type=int, default=512, help="segmentation input width")
    ap.add_argument("--preview-at", type=float, default=None, help="also write a still of the matte at this time")
    a = ap.parse_args()
    need("ffmpeg")
    try:
        import cv2
    except ImportError:
        die("pip install opencv-python-headless mediapipe")
    from _seg import Segmenter, available
    if not available():
        die("pip install mediapipe (person segmentation)")
    seg = Segmenter()
    info = probe(a.video)
    W, H, fps = info["width"], info["height"], info["fps"]
    guided = hasattr(cv2, "ximgproc")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12",
                            "-preset", "veryfast", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(a.video)
    ww = a.work_width
    wh = int(round(H * ww / W))
    i = 0
    preview_frame = int(a.preview_at * fps) if a.preview_at is not None else -1
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        small = cv2.resize(frame, (ww, wh), interpolation=cv2.INTER_AREA)
        person, _ = seg(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
        p = cv2.resize(person, (W, H), interpolation=cv2.INTER_LINEAR)
        if guided:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
            p = cv2.ximgproc.guidedFilter(gray, p.astype(np.float32), 8, 1e-3)
        else:
            p = cv2.GaussianBlur(p, (0, 0), 2.0)
        p = np.clip((p - a.lo) / (a.hi - a.lo), 0, 1)
        m = (p * 255).astype(np.uint8)
        enc.stdin.write(m.tobytes())
        if i == preview_frame:
            cv2.imwrite(str(Path(a.out).with_suffix(".png")), np.hstack([frame, cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)]))
        i += 1
        if i % 300 == 0:
            print(f"  {i} frames", file=sys.stderr)
    cap.release()
    seg.close()
    enc.stdin.close()
    enc.wait()
    if enc.returncode:
        die("encoder failed")
    print(f"wrote {a.out}: {i} frames, edges {'guided filter' if guided else 'soft blur (pip install opencv-contrib-python-headless for guided)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
