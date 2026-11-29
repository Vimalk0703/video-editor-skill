#!/usr/bin/env python3
"""Footage tips for the next recording, from what the edit measured. Plain words, at most --max tips.

Reads (whatever exists): edit/look/specs.json, edit/ranges.json, edit/space.json, edit/qa/report.json.
Prints the tips and, with --log, records each as a 'footage' entry in the learning log so repeated
issues are visible over time.

Usage: python3 tips.py --edit edit [--platform reels] [--max 3] [--log --video rag_take --project .]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def load(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--edit", default="edit")
    ap.add_argument("--platform", default="reels")
    ap.add_argument("--max", type=int, default=3)
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--video", default=None)
    ap.add_argument("--project", default=".")
    a = ap.parse_args()
    e = Path(a.edit)
    specs, ranges, space = load(e / "look" / "specs.json"), load(e / "ranges.json"), load(e / "space.json")
    tips = []   # (priority, topic, text)

    if specs:
        L = specs.get("audio_loudness") or {}
        if not specs.get("has_audio"):
            tips.append((0, "footage", "There was no audio track. Check the mic is connected before you record."))
        elif L.get("lufs") is not None and L["lufs"] < -30:
            tips.append((1, "footage", f"Your voice recorded quietly ({L['lufs']:.0f} LUFS). Move the mic closer, "
                                       "about a hand's width from your chin, or raise its gain."))
        if L.get("true_peak") is not None and L["true_peak"] > -0.5:
            tips.append((1, "footage", "Your audio touched 0 dB and may have clipped. Lower the mic gain a little."))
        vertical_platform = a.platform in ("reels", "tiktok", "shorts")
        if vertical_platform and specs.get("orientation") == "horizontal":
            tips.append((1, "footage", "You filmed horizontally for a vertical platform, so the sides got cropped. "
                                       "Turn the phone upright next time."))
        if specs.get("fps") and specs["fps"] < 24:
            tips.append((3, "footage", f"Recorded at {specs['fps']} fps. Set the camera to 30 fps for smoother video."))
        if specs.get("height", 0) < 1080 and specs.get("width", 0) < 1080:
            tips.append((3, "footage", "The video is below 1080p. Use 1080p or 4K in the camera settings."))

    if ranges:
        rs = ranges.get("ranges") or []
        floor = ranges.get("noise_floor_db")
        if floor is not None and floor > -45:
            tips.append((2, "footage", "There is noticeable background noise. Turn off fans or AC, close windows, "
                                       "and record in a room with soft furnishings."))
        if rs and rs[0]["start"] > 2.0:
            tips.append((3, "footage", f"You started speaking {rs[0]['start']:.0f} s in. Start talking the moment "
                                       "you hit record; your first line is your hook."))
        saved, total = ranges.get("saved_s", 0), ranges.get("source_duration", 0) or 1
        if saved / total > 0.25:
            tips.append((2, "footage", f"{saved:.0f} s of pauses were cut ({100 * saved / total:.0f} percent). "
                                       "Rehearse the script once out loud, or record in short sections."))

    if space and space.get("head_box"):
        x, y, w, h = space["head_box"]
        W, H = space["size"]
        top = space.get("safe_zone", [0, 0.11 * H])[1]
        if y < top:
            tips.append((2, "footage", "Your head sits in the top band where the app's buttons go. Lower the "
                                       "camera or step back so there is space above your head."))
        if y > 0.45 * H:
            tips.append((3, "footage", "You sit low in the frame. Raise the camera to eye level."))
        free = space.get("free_zones", {})
        if not free.get("top") and not free.get("left") and not free.get("right"):
            tips.append((2, "footage", "The frame had no empty space for graphics. Step back a little or leave a "
                                       "plain wall beside or above you."))

    tips.sort(key=lambda t: t[0])
    tips = tips[: a.max]
    if not tips:
        print("No footage issues worth mentioning. Keep recording the same way.")
        return 0
    print("Tips for your next recording:")
    for _, _, t in tips:
        print(f"- {t}")
    if a.log:
        learn = Path(__file__).with_name("learn.py")
        for _, topic, t in tips:
            subprocess.run([sys.executable, str(learn), "--project", a.project, "log", "--kind", "footage",
                            "--topic", topic, "--text", t[:240], "--source", "observed"]
                           + (["--video", a.video] if a.video else []), check=False, capture_output=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
