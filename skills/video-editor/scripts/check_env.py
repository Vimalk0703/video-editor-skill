#!/usr/bin/env python3
"""Check the tools the video-editor skill needs and print install hints.

Usage: python3 check_env.py [--json]
Exit code 0 when the required tools are present (optional ones may be missing).
"""
import argparse
import importlib.util
import json
import platform
import sys
import shutil
import subprocess

REQUIRED = ["ffmpeg", "ffprobe", "python:numpy"]
OPTIONAL = {
    "python:faster_whisper": "word level transcription in any language (recommended)",
    "python:cv2": "space measurement, frame analysis (opencv-python-headless)",
    "python:mediapipe": "person matte and better space measurement",
    "node": "Node.js 22+ for HyperFrames motion graphics",
    "npx": "runs HyperFrames (npx hyperframes ...)",
}

HINTS = {
    "Darwin": {
        "ffmpeg": "brew install ffmpeg", "ffprobe": "brew install ffmpeg", "node": "brew install node",
        "npx": "brew install node",
    },
    "Linux": {
        "ffmpeg": "sudo apt-get install -y ffmpeg", "ffprobe": "sudo apt-get install -y ffmpeg",
        "node": "install Node 22 from https://nodejs.org or with nvm", "npx": "comes with Node",
    },
    "Windows": {
        "ffmpeg": "winget install Gyan.FFmpeg", "ffprobe": "winget install Gyan.FFmpeg",
        "node": "winget install OpenJS.NodeJS.LTS", "npx": "comes with Node",
    },
}
PIP = {
    "python:numpy": "numpy", "python:faster_whisper": "faster-whisper",
    "python:cv2": "opencv-python-headless", "python:mediapipe": "mediapipe",
}


def present(item: str) -> tuple[bool, str]:
    if item.startswith("python:"):
        mod = item.split(":", 1)[1]
        return importlib.util.find_spec(mod) is not None, ""
    path = shutil.which(item)
    if not path:
        return False, ""
    ver = ""
    try:
        flag = "-version" if item in ("ffmpeg", "ffprobe") else "--version"
        out = subprocess.run([item, flag], capture_output=True, text=True, timeout=20).stdout
        ver = (out.splitlines() or [""])[0][:60]
    except Exception:
        pass
    return True, ver


def ffmpeg_features() -> dict:
    if not shutil.which("ffmpeg"):
        return {}
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return {f: (f" {f} " in out) for f in ["ass", "ebur128", "sidechaincompress", "alimiter", "loudnorm"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="machine readable output")
    a = ap.parse_args()
    osname = platform.system()
    hints = HINTS.get(osname, HINTS["Linux"])
    report = {"os": osname, "required": {}, "optional": {}, "ffmpeg_filters": ffmpeg_features()}
    ok = sys.version_info >= (3, 10)
    report["required"]["Python 3.10+"] = {"ok": ok, "version": platform.python_version()}
    for item in REQUIRED:
        has, ver = present(item)
        report["required"][item] = {"ok": has, "version": ver}
        ok &= has
    for item in OPTIONAL:
        has, ver = present(item)
        report["optional"][item] = {"ok": has, "version": ver, "for": OPTIONAL[item]}
    if shutil.which("node"):
        try:
            v = subprocess.run(["node", "-v"], capture_output=True, text=True).stdout.strip().lstrip("v")
            report["optional"]["node"]["major"] = int(v.split(".")[0])
        except Exception:
            pass
    if a.json:
        print(json.dumps(report, indent=2))
        return 0 if ok else 1

    print(f"video-editor environment check ({osname})\n")
    for section in ("required", "optional"):
        print(section.upper())
        for item, r in report[section].items():
            mark = "ok  " if r["ok"] else "MISS"
            extra = r.get("version") or r.get("for", "")
            print(f"  [{mark}] {item:24s} {extra}")
            if not r["ok"]:
                fix = f"pip install {PIP[item]}" if item in PIP else hints.get(item, "")
                print(f"         install: {fix}")
        print()
    feats = report["ffmpeg_filters"]
    if feats:
        missing = [k for k, v in feats.items() if not v]
        print("FFMPEG FILTERS:", "all present" if not missing else f"missing {missing} (install a full ffmpeg build)")
    node = report["optional"].get("node", {})
    if node.get("ok") and node.get("major", 22) < 22:
        print("NOTE: HyperFrames wants Node 22 or newer.")
    print("\nResult:", "ready" if ok else "install the MISSING required items above")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
