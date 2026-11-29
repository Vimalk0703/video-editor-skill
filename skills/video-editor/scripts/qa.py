#!/usr/bin/env python3
"""Quality check a render before anyone sees it. Also usable as a deterministic eval grader.

Checks: size, fps, duration, audio present, loudness (about -14 LUFS), true peak (<= -1 dBTP),
black stretches, frozen stretches, long silences. Writes for you to LOOK at:
  sheet.jpg       12 frames with the platform safe zone outlined (outside area shaded)
  hook.jpg        frames at 0, 0.5, 1, 1.5, 2 and 3 s (does the hook move?)
  report.json     every measurement and verdict

Usage:
  python3 qa.py edit/final.mp4 --platform reels --out edit/qa
        [--expect-size 1080x1920] [--expect-fps 30] [--min-duration 20 --max-duration 90]
        [--lufs -14 --lufs-tol 1.5] [--allow-silence 1.5]
Exit code 1 when a blocking check fails.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import SAFE_ZONES, ensure_dir, fmt_t, loudness, need, parse_size, probe, run, save_json  # noqa: E402


def detect(path, vf=None, af=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path)]
    if vf:
        cmd += ["-vf", vf, "-an"]
    if af:
        cmd += ["-af", af, "-vn"]
    cmd += ["-f", "null", "-"]
    return run(cmd, check=False).stderr


def spans(txt, start_key, end_key):
    starts = [float(x) for x in re.findall(start_key + r"[:=]\s*(-?[\d.]+)", txt)]
    ends = [float(x) for x in re.findall(end_key + r"[:=]\s*(-?[\d.]+)", txt)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def zone_for(platform, W, H):
    x0, y0, x1, y1 = SAFE_ZONES[platform]
    ref_w, ref_h = (1920, 1080) if platform == "youtube" else (1080, {"feed45": 1350, "square": 1080}.get(platform, 1920))
    sx, sy = W / ref_w, H / ref_h
    return int(x0 * sx), int(y0 * sy), int(x1 * sx), int(y1 * sy)


def sheet(video, times, out, W, H, zone, cols, tile_w=360):
    tmp = ensure_dir(Path(out).parent / "_qa_tiles")
    x0, y0, x1, y1 = zone
    shade = (f"drawbox=x=0:y=0:w={W}:h={y0}:color=black@0.45:t=fill,"
             f"drawbox=x=0:y={y1}:w={W}:h={H - y1}:color=black@0.45:t=fill,"
             f"drawbox=x=0:y={y0}:w={x0}:h={y1 - y0}:color=black@0.45:t=fill,"
             f"drawbox=x={x1}:y={y0}:w={W - x1}:h={y1 - y0}:color=black@0.45:t=fill,"
             f"drawbox=x={x0}:y={y0}:w={x1 - x0}:h={y1 - y0}:color=lime@0.9:t=4")
    tiles = []
    for i, t in enumerate(times):
        p = tmp / f"q{i:02d}.jpg"
        label = fmt_t(t).replace(":", r"\:")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", "-vf",
             f"{shade},scale={tile_w}:-2,drawtext=text='{label}':x=8:y=8:fontsize=24:fontcolor=white:"
             "box=1:boxcolor=black@0.7:boxborderw=4", str(p)])
        tiles.append(p)
    n = len(tiles)
    cells = []
    for i in range(n):
        c, r = i % cols, i // cols
        cells.append(("+".join(["w0"] * c) or "0") + "_" + ("+".join(["h0"] * r) or "0"))
    ins = []
    for p in tiles:
        ins += ["-i", str(p)]
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex",
         f"xstack=inputs={n}:layout={'|'.join(cells)}:fill=black", "-q:v", "3", str(out)])
    for p in tiles:
        p.unlink()
    tmp.rmdir()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--platform", choices=sorted(SAFE_ZONES), default="reels")
    ap.add_argument("--out", default="edit/qa")
    ap.add_argument("--expect-size", default=None)
    ap.add_argument("--expect-fps", type=float, default=None)
    ap.add_argument("--min-duration", type=float, default=None)
    ap.add_argument("--max-duration", type=float, default=None)
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--lufs-tol", type=float, default=1.5)
    ap.add_argument("--max-true-peak", type=float, default=-1.0)
    ap.add_argument("--allow-silence", type=float, default=1.5, help="longest silence that is fine (s)")
    ap.add_argument("--allow-freeze", type=float, default=3.5, help="longest frozen picture that is fine (s); end holds excepted")
    a = ap.parse_args()
    need("ffmpeg")
    out = ensure_dir(a.out)
    info = probe(a.video)
    W, H, D = info["width"], info["height"], info["duration"]
    checks = []

    def check(name, ok, detail, blocking=True):
        checks.append({"check": name, "status": "PASS" if ok else ("FAIL" if blocking else "WARN"), "detail": detail})

    if a.expect_size:
        ew, eh = parse_size(a.expect_size)
        check("size", (W, H) == (ew, eh), f"{W}x{H} (expected {ew}x{eh})")
    else:
        check("size", W % 2 == 0 and H % 2 == 0, f"{W}x{H}")
    if a.expect_fps:
        check("fps", abs(info["fps"] - a.expect_fps) < 0.05, f"{info['fps']} (expected {a.expect_fps})")
    if a.min_duration is not None or a.max_duration is not None:
        lo, hi = a.min_duration or 0, a.max_duration or 1e9
        check("duration", lo <= D <= hi, f"{D:.2f} s (allowed {lo} to {hi})")
    check("audio", info["has_audio"], "audio track present" if info["has_audio"] else "no audio track")
    check("codec", info.get("vcodec") == "h264" and info.get("pix_fmt") == "yuv420p",
          f"{info.get('vcodec')} {info.get('pix_fmt')} (h264 yuv420p plays everywhere)", blocking=False)

    L = loudness(a.video) if info["has_audio"] else {"lufs": None, "true_peak": None, "lra": None}
    if info["has_audio"]:
        ok = L["lufs"] is not None and abs(L["lufs"] - a.lufs) <= a.lufs_tol
        check("loudness", ok, f"{L['lufs']} LUFS (target {a.lufs} +-{a.lufs_tol})")
        check("true_peak", L["true_peak"] is not None and L["true_peak"] <= a.max_true_peak + 0.05,
              f"{L['true_peak']} dBTP (max {a.max_true_peak})")
        sil = detect(a.video, af="silencedetect=n=-45dB:d=0.5")
        sl = [(s, e) for s, e in spans(sil, "silence_start", "silence_end")]
        long_sil = [(s, e) for s, e in sl if (e if e is not None else D) - s > a.allow_silence
                    and s > 0.3 and (e is None or e < D - 0.5)]
        check("silences", not long_sil, f"{len(long_sil)} silences over {a.allow_silence} s inside the video"
              + (": " + ", ".join(f"{fmt_t(s)}" for s, _ in long_sil[:6]) if long_sil else ""), blocking=False)

    blk = detect(a.video, vf="blackdetect=d=0.25:pix_th=0.08")
    blacks = spans(blk, "black_start", "black_end")
    check("black_frames", not blacks, f"{len(blacks)} black stretches"
          + (": " + ", ".join(fmt_t(s) for s, _ in blacks[:6]) if blacks else ""))
    frz = detect(a.video, vf=f"freezedetect=n=0.003:d={a.allow_freeze}")
    freezes = spans(frz, "freeze_start", "freeze_end")
    freezes = [(s, e) for s, e in freezes if e is not None and e < D - 0.3]  # final hold is fine
    check("frozen_picture", not freezes, f"{len(freezes)} frozen stretches over {a.allow_freeze} s"
          + (": " + ", ".join(fmt_t(s) for s, _ in freezes[:6]) if freezes else ""), blocking=False)

    zone = zone_for(a.platform, W, H)
    times = [D * (i + 0.5) / 12 for i in range(12)]
    sheet(a.video, times, out / "sheet.jpg", W, H, zone, cols=6)
    hook_t = [t for t in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0) if t < D]
    sheet(a.video, hook_t, out / "hook.jpg", W, H, zone, cols=len(hook_t))

    report = {"video": a.video, "specs": info, "loudness": L, "platform": a.platform, "safe_zone": zone,
              "checks": checks, "images": [str(out / "sheet.jpg"), str(out / "hook.jpg")]}
    save_json(report, out / "report.json")
    for c in checks:
        print(f"[{c['status']}] {c['check']}: {c['detail']}")
    print(f"LOOK AT: {out/'sheet.jpg'} (safe zone in green) and {out/'hook.jpg'} (first 3 s)")
    failed = any(c["status"] == "FAIL" for c in checks)
    print("RESULT:", "FAIL" if failed else "PASS (now walk references/quality-bar.md)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
