#!/usr/bin/env python3
"""Cut keep ranges out of one or more sources, frame accurate, with click free joins.

Each range is snapped to whole frames; its audio is trimmed to exactly that frame count and faded
30 ms at both ends, so sync never drifts no matter how many cuts. Video segments are joined losslessly,
audio is joined sample exact, then muxed once. Also conforms the canvas (crop or pad to --size),
tone maps HDR to Rec.709, and writes timeline.json (source time -> output time).

Usage:
  python3 cut.py <video> --ranges edit/ranges.json --size 1080x1920 --fps 30 --out edit/base.mp4
  python3 cut.py --ranges edit/ranges.json ...          (source taken from ranges.json)
  python3 cut.py <video> --size 1080x1920 --out edit/base.mp4   (no ranges: conform the whole take)
  python3 cut.py --timeline edit/timeline.json --map 12.30      (print the output time of a source time)

ranges.json: {"source": "/abs/a.mp4", "ranges": [{"start": 1.2, "end": 5.6}, {"source": "/abs/b.mp4", ...}]}
Per range options: "source", "focus_x", "focus_y" (0..1 crop centre for --fit cover).
Never flips footage. --hflip exists only for when the user explicitly asks for a mirror.
"""
import argparse
import shutil
import subprocess
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, ensure_dir, load_json, map_time, need, parse_size, probe, run, save_json  # noqa: E402

AR = 48000
FADE = 0.03


def has_filter(name):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return f" {name} " in out


def vf_chain(info, W, H, fps, fit, fx, fy, hflip, tonemap):
    f = []
    if info.get("hdr") and tonemap:
        f.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                 "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    f.append(f"fps={fps}")
    if fit == "pad":
        f.append(f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos")
        f.append(f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black")
    else:
        f.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos")
        f.append(f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}")
    if hflip:
        f.append("hflip")
    f.append("setsar=1,format=yuv420p")
    return ",".join(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--ranges", default=None)
    ap.add_argument("--size", default=None, help="output canvas, e.g. 1080x1920 (default: source size)")
    ap.add_argument("--fps", type=float, default=None, help="output fps (default: source fps)")
    ap.add_argument("--fit", choices=["cover", "pad"], default="cover")
    ap.add_argument("--focus-x", type=float, default=0.5)
    ap.add_argument("--focus-y", type=float, default=0.5)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--preset", default="veryfast")
    ap.add_argument("--hflip", action="store_true", help="mirror; ONLY when the user explicitly asks")
    ap.add_argument("--out", default="edit/base.mp4")
    ap.add_argument("--timeline", default=None, help="with --map: timeline.json to read")
    ap.add_argument("--map", type=float, default=None, help="print output time for this source time")
    a = ap.parse_args()

    if a.map is not None:
        tl = load_json(a.timeline or "edit/timeline.json")
        print(map_time(tl, a.map))
        return 0

    need("ffmpeg")
    spec = load_json(a.ranges) if a.ranges else {"ranges": []}
    default_src = a.video or spec.get("source")
    if not default_src:
        die("give a video or a ranges.json with a 'source'")
    ranges = spec.get("ranges") or []
    if not ranges:
        d = probe(default_src)["duration"]
        ranges = [{"start": 0.0, "end": d}]

    first = probe(default_src)
    W, H = parse_size(a.size) if a.size else (first["width"], first["height"])
    W, H = W - W % 2, H - H % 2
    fps = a.fps or first["fps"]
    tonemap = has_filter("zscale")
    out = Path(a.out)
    work = ensure_dir(out.parent / "_segments")
    for p in work.glob("*"):
        p.unlink()

    infos = {}
    segments, vlist, out_t = [], [], 0.0
    total_samples = 0
    wav_parts = []
    for i, r in enumerate(ranges):
        src = r.get("source", default_src)
        if src not in infos:
            infos[src] = probe(src)
        info = infos[src]
        s = round(float(r["start"]) * fps) / fps
        n = max(1, round((float(r["end"]) - float(r["start"])) * fps))
        s = max(0.0, min(s, info["duration"] - 1 / fps))
        n = min(n, int((info["duration"] - s) * fps))
        if n <= 0:
            continue
        dur = n / fps
        vf = vf_chain(info, W, H, fps, a.fit, r.get("focus_x", a.focus_x), r.get("focus_y", a.focus_y),
                      a.hflip, tonemap)
        vseg = work / f"v{i:04d}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s:.6f}", "-i", src, "-an", "-vf", vf,
             "-frames:v", str(n), "-c:v", "libx264", "-crf", str(a.crf), "-preset", a.preset,
             "-r", str(fps), "-video_track_timescale", "90000", str(vseg)])
        nsamp = int(round(dur * AR))
        aseg = work / f"a{i:04d}.wav"
        if info["has_audio"]:
            af = (f"aresample={AR},atrim=0:{dur:.6f},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d={FADE},afade=t=out:st={max(0, dur - FADE):.6f}:d={FADE},apad")
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s:.6f}", "-i", src, "-vn", "-af", af,
                 "-ac", "1", "-ar", str(AR), "-c:a", "pcm_s16le", "-t", f"{dur:.6f}", str(aseg)])
        else:
            run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={AR}:cl=mono",
                 "-t", f"{dur:.6f}", "-c:a", "pcm_s16le", str(aseg)])
        wav_parts.append((aseg, nsamp))
        vlist.append(vseg)
        segments.append({"index": i, "source": str(Path(src).resolve()), "src_start": round(s, 4),
                         "src_end": round(s + dur, 4), "out_start": round(out_t, 4),
                         "out_end": round(out_t + dur, 4), "frames": n})
        out_t += dur
        total_samples += nsamp

    if not vlist:
        die("no usable ranges")

    # Join video losslessly.
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in vlist))
    vjoined = work / "video.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vjoined)])

    # Join audio sample exact (pad or trim each part to its frame aligned sample count).
    ajoined = work / "audio.wav"
    with wave.open(str(ajoined), "wb") as wout:
        wout.setnchannels(1); wout.setsampwidth(2); wout.setframerate(AR)
        for path, nsamp in wav_parts:
            with wave.open(str(path), "rb") as win:
                data = win.readframes(win.getnframes())
            want = nsamp * 2
            data = data[:want] + b"\x00" * max(0, want - len(data))
            wout.writeframes(data)

    ensure_dir(out.parent)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(vjoined), "-i", str(ajoined), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(AR), "-movflags", "+faststart",
         "-shortest", str(out)])
    # Keep a lossless copy of the voice for mixing (avoids a second AAC generation).
    shutil.copy(ajoined, out.with_suffix(".voice.wav"))

    timeline = {"output": str(out.resolve()), "width": W, "height": H, "fps": fps,
                "duration": round(out_t, 4), "segments": segments}
    tl_path = out.parent / "timeline.json"
    save_json(timeline, tl_path)
    for p in work.glob("*"):
        p.unlink()
    work.rmdir()
    src_total = sum(infos[k]["duration"] for k in infos)
    print(f"wrote {out} ({W}x{H} @ {fps} fps, {out_t:.2f} s from {len(segments)} ranges; "
          f"sources {src_total:.1f} s) and {tl_path}; voice track {out.with_suffix('.voice.wav')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
