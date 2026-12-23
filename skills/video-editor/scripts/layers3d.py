#!/usr/bin/env python3
"""Render a rotating, exploding stack of three shaded 3D slabs as a transparent MOV."""
import argparse
import math
import subprocess
from pathlib import Path

import numpy as np

from _common import die, need


def frame(side, t):
    # Orthographic projection. Intersect parallel camera rays with each oriented
    # box in local space. The closest face supplies the normal and depth.
    yaw, pitch = .55 + 1.15 * t, .47 + .18 * math.sin(math.pi * t)
    c, s = math.cos(yaw), math.sin(yaw)
    a, b = math.cos(pitch), math.sin(pitch)
    rotation = np.array([[c, 0, s], [b*s, a, -b*c], [-a*s, b, a*c]], dtype=np.float32)
    axis = (np.arange(side, dtype=np.float32) + .5) / side * 2 - 1
    xy = np.stack(np.meshgrid(axis, axis), axis=-1)
    origin = xy @ rotation[:2]
    direction = rotation[2]
    half = np.array([.49, .061, .37], dtype=np.float32)
    depth = np.full((side, side), np.inf)
    rgba = np.zeros((side, side, 4), dtype=np.uint8)
    spacing = .15 + .27 * math.sin(math.pi*t)**2
    for j, color in enumerate(((93, 225, 218), (109, 151, 255), (177, 127, 246))):
        pos = origin.copy()
        pos[:, :, 1] -= (j - 1) * spacing
        near, far = (-half-pos)/direction, (half-pos)/direction
        entry = np.minimum(near, far)
        z = entry.max(axis=2)
        hit = (z < depth) & (z <= np.maximum(near, far).min(axis=2))
        depth[hit] = z[hit]
        normal = entry[hit].argmax(axis=1)
        light = np.array([.66, 1., .83])[normal, None]
        # A thin bevel highlight follows the edge of each visible face.
        margin = half - np.abs(pos[hit] + z[hit, None]*direction)
        rim = np.partition(margin, 1, axis=1)[:, 1:2] < .009
        rgba[hit, :3] = np.minimum(255, light * color + 42*rim)
        rgba[hit, 3] = 255
    return rgba


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--seconds", type=float, default=2)
    ap.add_argument("--box", required=True, help="left,top,side in output pixels inside a measured free zone")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    try:
        w, h = map(int, args.size.split("x"))
        x, y, side = map(int, args.box.split(","))
    except ValueError:
        die("expected WIDTHxHEIGHT and --box left,top,side")
    if not (0 <= x and 0 <= y and 32 <= side <= 1080 and x+side <= w <= 4096 and y+side <= h <= 4096):
        die("use a 32..1080 px square inside the canvas")
    if not (1 <= args.fps <= 120 and .1 <= args.seconds <= 15):
        die("use 1..120 fps and 0.1..15 seconds")
    out = Path(args.out).resolve()
    if out.exists() or out.suffix.lower() != ".mov":
        die("choose a fresh .mov path")
    out.parent.mkdir(parents=True, exist_ok=True)
    count = max(2, round(args.fps*args.seconds))
    cmd = [need("ffmpeg"), "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgba",
           "-s", f"{side}x{side}", "-framerate", str(args.fps), "-i", "pipe:0",
           "-vf", f"pad={w}:{h}:{x}:{y}:color=black@0,format=argb", "-c:v", "qtrle", str(out)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(count):
            proc.stdin.write(frame(side, i/(count-1)).tobytes())
    if proc.returncode:
        die("overlay render failed")
    print(f"{count} frames at {args.fps} fps -> {out}")


if __name__ == "__main__":
    main()
