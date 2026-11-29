#!/usr/bin/env python3
"""Find real speech from the audio envelope and write keep ranges that drop long pauses.

Speech recognisers often hide seconds of silence inside one long "word". This script trusts the audio:
it measures energy every 10 ms, finds speech islands, and cuts only gaps of at least --min-pause.
With --words, each range lists the words it contains so you can drop slips and fillers by hand.

Writes ranges.json:
  {"source": ..., "ranges": [{"start": 0.42, "end": 6.85, "text": "..."}], "saved_s": 7.9, ...}

Usage:
  python3 pauses.py <video> --out edit/ranges.json [--words edit/transcripts/x.json]
                    [--min-pause 0.35] [--pad-in 0.06] [--pad-out 0.09] [--trim-only]
Rough thresholds: punchy short form 0.25 to 0.35, explainers 0.4, calm long form 0.6.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, load_json, need, probe, save_json  # noqa: E402

SR = 16000
HOP = 0.01


def envelope_db(video):
    import numpy as np
    need("ffmpeg")
    # High pass removes rumble that would otherwise read as "speech".
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR),
                        "-af", "highpass=f=90", "-f", "f32le", "-"], capture_output=True)
    if p.returncode != 0:
        die("could not decode audio")
    x = np.frombuffer(p.stdout, dtype=np.float32)
    hop = int(HOP * SR)
    n = len(x) // hop
    if n == 0:
        die("audio too short")
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    # light smoothing (30 ms) so plosive gaps inside words are not read as pauses
    k = np.ones(3) / 3
    return np.convolve(db, k, mode="same")


def islands(db, thr_db=None, min_island=0.08):
    import numpy as np
    floor = float(np.percentile(db, 10))
    loud = float(np.percentile(db, 95))
    thr = thr_db if thr_db is not None else floor + max(10.0, 0.3 * (loud - floor))
    on = db > thr
    out, start = [], None
    for i, v in enumerate(on):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append([start * HOP, i * HOP])
            start = None
    if start is not None:
        out.append([start * HOP, len(on) * HOP])
    out = [s for s in out if s[1] - s[0] >= min_island]
    return out, thr, floor


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/ranges.json")
    ap.add_argument("--words", default=None, help="transcript json from transcribe.py")
    ap.add_argument("--min-pause", type=float, default=0.35)
    ap.add_argument("--pad-in", type=float, default=0.06, help="seconds kept before speech")
    ap.add_argument("--pad-out", type=float, default=0.09, help="seconds kept after speech")
    ap.add_argument("--threshold-db", type=float, default=None, help="override the speech threshold")
    ap.add_argument("--trim-only", action="store_true", help="only trim silence at the start and end")
    a = ap.parse_args()

    info = probe(a.video)
    if not info["has_audio"]:
        die("no audio track; write ranges.json by hand")
    db = envelope_db(a.video)
    isl, thr, floor = islands(db, a.threshold_db)
    if not isl:
        die("no speech found; try --threshold-db lower than the floor printed by a quieter file")
    dur = info["duration"]

    # Merge islands separated by less than the minimum pause.
    merged = [isl[0][:]]
    for s, e in isl[1:]:
        if a.trim_only or s - merged[-1][1] < a.min_pause:
            merged[-1][1] = e
        else:
            merged.append([s, e])

    ranges = []
    for s, e in merged:
        rs, re_ = max(0.0, s - a.pad_in), min(dur, e + a.pad_out)
        if ranges and rs <= ranges[-1]["end"] + 0.04:   # pads would touch: keep as one range
            ranges[-1]["end"] = re_
        else:
            ranges.append({"start": round(rs, 3), "end": round(re_, 3)})

    if a.words:
        words = load_json(a.words)["words"]
        for r in ranges:
            inside = [w for w in words if r["start"] - 0.05 <= (w["s"] + w["e"]) / 2 <= r["end"] + 0.05]
            r["text"] = " ".join(w["w"] for w in inside)
            # Warn when a word's core straddles an edge (possible clipped word).
            for w in words:
                core_s, core_e = w["s"] + 0.04, w["e"] - 0.04
                for edge in (r["start"], r["end"]):
                    if core_s < edge < core_e and (w["e"] - w["s"]) < 1.2:
                        r.setdefault("check", []).append(f"edge {edge:.2f} inside '{w['w']}'")

    kept = sum(r["end"] - r["start"] for r in ranges)
    data = {"source": str(Path(a.video).resolve()), "min_pause": a.min_pause, "threshold_db": round(thr, 1),
            "noise_floor_db": round(floor, 1), "source_duration": round(dur, 3),
            "kept_duration": round(kept, 3), "saved_s": round(dur - kept, 3),
            "ranges": ranges}
    save_json(data, a.out)
    flagged = sum(1 for r in ranges if r.get("check"))
    print(f"{len(ranges)} ranges, kept {kept:.1f} s of {dur:.1f} s (saved {dur - kept:.1f} s); "
          f"threshold {thr:.1f} dB over floor {floor:.1f} dB -> {a.out}")
    if flagged:
        print(f"  {flagged} ranges have edges inside a word (see 'check'); word times can be loose, "
              "look at those joins")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
