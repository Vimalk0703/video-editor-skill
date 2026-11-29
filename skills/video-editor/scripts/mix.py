#!/usr/bin/env python3
"""Mix voice, sound effects and an optional music bed, then report measured levels.

Voice chain: high pass 75 Hz, compressor 3:1, gain to --voice-target LUFS.
SFX: each cue is placed so the sound's PEAK lands on its time (not its start).
Bed: optional, faded, gain staged and (with --duck) sidechain ducked under the voice.
Final: summed without normalisation, limiter with auto level OFF, then measured.

cues.json: [{"t": 2.04, "sfx": "pop", "gain_db": -2}, {"t": 5.1, "sfx": "/abs/custom.wav"}]
           (or {"cues": [...]}); "sfx" is a name in --sfx-dir or a path; gain_db is relative to --sfx-gain.

Usage:
  python3 mix.py --voice edit/base.mp4 --cues edit/cues.json --out edit/mix.wav
                 [--bed music.mp3 --bed-gain -17.5 --bed-start 10 --duck] [--end-hold 2.0]
Prints LUFS for every stem and the gaps to the voice. Targets: SFX about 20 dB under, bed 13 to 16 dB.
"""
import argparse
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, ensure_dir, load_json, loudness, need, probe, run, save_json  # noqa: E402

AR = 48000


def read_wav_any(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(AR), "-f", "f32le", "-"],
                       capture_output=True)
    if p.returncode != 0:
        die(f"cannot read audio {path}")
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(AR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def peak_offset(x):
    """Seconds from the start of a sound to its loudest 10 ms."""
    hop = int(0.01 * AR)
    n = max(1, len(x) // hop)
    env = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1))
    return float(np.argmax(env)) * hop / AR


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--voice", required=True, help="base video or a wav; uses <base>.voice.wav when present")
    ap.add_argument("--cues", default=None)
    ap.add_argument("--sfx-dir", default="edit/sfx")
    ap.add_argument("--sfx-under", type=float, default=22.0,
                    help="level the whole SFX stem to this many dB under the voice (LUFS); cue gain_db stays relative")
    ap.add_argument("--sfx-gain", type=float, default=None, help="fixed dB for every effect instead of --sfx-under")
    ap.add_argument("--bed", default=None)
    ap.add_argument("--bed-under", type=float, default=14.0,
                    help="level the (ducked) bed to this many dB under the voice (LUFS)")
    ap.add_argument("--bed-gain", type=float, default=None, help="fixed dB for the bed instead of --bed-under")
    ap.add_argument("--bed-start", type=float, default=0.0, help="seconds into the music track")
    ap.add_argument("--bed-fade-in", type=float, default=0.5)
    ap.add_argument("--bed-fade-out", type=float, default=1.5)
    ap.add_argument("--bed-end", type=float, default=None, help="output time where the bed has faded out")
    ap.add_argument("--duck", action="store_true", help="sidechain duck the bed under the voice")
    ap.add_argument("--voice-target", type=float, default=-14.0)
    ap.add_argument("--no-voice-chain", action="store_true", help="keep the voice as is (already mastered)")
    ap.add_argument("--end-hold", type=float, default=0.0, help="extra seconds of room after the voice ends")
    ap.add_argument("--limit-db", type=float, default=-1.5, help="limiter ceiling in dBFS")
    ap.add_argument("--out", default="edit/mix.wav")
    a = ap.parse_args()
    need("ffmpeg")

    out = Path(a.out)
    stems = ensure_dir(out.parent / "stems")
    vsrc = Path(a.voice)
    cand = vsrc.with_suffix(".voice.wav")
    if vsrc.suffix.lower() != ".wav" and cand.exists():
        vsrc = cand
    vdur = probe(vsrc)["duration"]
    D = vdur + a.end_hold
    N = int(round(D * AR))

    # 1. Voice
    vproc = stems / "voice.wav"
    if a.no_voice_chain:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vsrc), "-ac", "1", "-ar", str(AR),
             "-af", f"apad=whole_dur={D:.4f}", "-c:a", "pcm_s16le", str(vproc)])
    else:
        tmp = stems / "_voice_pre.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(vsrc), "-ac", "1", "-ar", str(AR), "-af",
             "highpass=f=75,acompressor=threshold=0.063:ratio=3:attack=5:release=150:makeup=1,"
             f"apad=whole_dur={D:.4f}", "-c:a", "pcm_s16le", str(tmp)])
        L = loudness(tmp)["lufs"]
        if L is None:
            die("voice is silent")
        gain = a.voice_target - L
        run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", f"volume={gain:.2f}dB",
             "-c:a", "pcm_s16le", str(vproc)])
        tmp.unlink()
    voice = read_wav_any(vproc)[:N]
    voice = np.pad(voice, (0, max(0, N - len(voice))))

    layers = [voice]
    report = {"duration": round(D, 3), "cues": 0}

    # 2. SFX
    sfx = np.zeros(N)
    if a.cues:
        cues = load_json(a.cues)
        cues = cues.get("cues", cues) if isinstance(cues, dict) else cues
        cache = {}
        sdir = Path(a.sfx_dir)
        for c in cues:
            name = str(c["sfx"])
            path = Path(name) if ("/" in name or name.endswith(".wav")) else sdir / f"{name}.wav"
            if not path.exists():
                die(f"sfx '{name}' not found at {path} (run make_sfx.py --out {sdir})")
            if path not in cache:
                x = read_wav_any(path)
                cache[path] = (x, peak_offset(x))
            x, pk = cache[path]
            align = c.get("align", "peak")
            start = float(c["t"]) - (pk if align == "peak" else 0.0)
            g = 10 ** (((a.sfx_gain if a.sfx_gain is not None else -12.0) + float(c.get("gain_db", 0))) / 20)
            i0 = int(round(start * AR))
            j0 = max(0, -i0)
            i0 = max(0, i0)
            seg = x[j0: j0 + max(0, N - i0)] * g
            sfx[i0: i0 + len(seg)] += seg
        report["cues"] = len(cues)
        if a.sfx_gain is None and np.any(sfx):
            k = max(1.0, float(np.max(np.abs(sfx))) / 0.99)      # measure a non clipping copy
            write_wav(stems / "sfx.wav", sfx / k)
            Ls0 = loudness(stems / "sfx.wav")["lufs"]
            if Ls0 is not None:
                current = Ls0 + 20 * np.log10(k)
                sfx *= 10 ** ((a.voice_target - a.sfx_under - current) / 20)
        write_wav(stems / "sfx.wav", sfx)
        layers.append(sfx)

    # 3. Bed
    if a.bed:
        bed_raw = stems / "_bed_raw.wav"
        end = a.bed_end if a.bed_end else D
        fo_start = max(0.0, end - a.bed_fade_out)
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a.bed_start:.3f}", "-i", a.bed, "-t", f"{end:.3f}",
             "-ac", "1", "-ar", str(AR), "-af",
             f"afade=t=in:d={a.bed_fade_in},afade=t=out:st={fo_start:.3f}:d={a.bed_fade_out},"
             f"apad=whole_dur={D:.4f}", "-c:a", "pcm_s16le", str(bed_raw)])
        # Normalise the raw bed to -20 LUFS first so ducking behaves the same for any track.
        Lr = loudness(bed_raw)["lufs"]
        if Lr is None:
            die("music bed is silent")
        bed_norm = stems / "_bed_norm.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(bed_raw), "-af", f"volume={-20 - Lr:.2f}dB",
             "-c:a", "pcm_s16le", str(bed_norm)])
        bed_raw.unlink()
        bed_raw = bed_norm
        bed_path = stems / "bed.wav"
        if a.duck:
            run(["ffmpeg", "-y", "-v", "error", "-i", str(bed_raw), "-i", str(vproc), "-filter_complex",
                 "[0:a][1:a]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400:makeup=1[d]",
                 "-map", "[d]", "-c:a", "pcm_s16le", str(bed_path)])
            bed_raw.unlink()
        else:
            bed_raw.rename(bed_path)
        bed = read_wav_any(bed_path)[:N]
        Lb0 = loudness(bed_path)["lufs"]
        bed_gain = a.bed_gain if a.bed_gain is not None else (a.voice_target - a.bed_under) - (Lb0 or -20)
        bed = bed * 10 ** (bed_gain / 20)
        write_wav(bed_path, bed)
        layers.append(np.pad(bed, (0, max(0, N - len(bed)))))

    # 4. Sum, limit (auto level OFF), measure
    mixed = np.sum(layers, axis=0)
    pre = stems / "_premix.wav"
    peak = np.max(np.abs(mixed)) + 1e-12
    pre_gain = 1.0 if peak <= 0.99 else 0.99 / peak   # keep the float sum from clipping int16
    write_wav(pre, mixed * pre_gain)
    lim = 10 ** (a.limit_db / 20)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af",
         f"alimiter=limit={lim:.4f}:attack=5:release=50:level=disabled",
         "-ar", str(AR), "-c:a", "pcm_s16le", str(out)])
    pre.unlink()

    Lv = loudness(vproc)
    Lf = loudness(out)
    report.update({"final": Lf, "voice": Lv})
    lines = [f"final: {Lf['lufs']} LUFS, true peak {Lf['true_peak']} dBTP",
             f"voice: {Lv['lufs']} LUFS"]
    warns = []
    if a.cues:
        Ls = loudness(stems / "sfx.wav")
        report["sfx"] = Ls
        if Ls["lufs"] is not None and Lv["lufs"] is not None:
            gap = Lv["lufs"] - Ls["lufs"]
            report["voice_minus_sfx_db"] = round(gap, 1)
            lines.append(f"sfx stem: {Ls['lufs']} LUFS -> {gap:.1f} dB under the voice (target about 20)")
            if gap < 15:
                warns.append(f"SFX only {gap:.1f} dB under the voice: lower --sfx-gain by {18 - gap:.0f} dB")
    if a.bed:
        Lb = loudness(stems / "bed.wav")
        report["bed"] = Lb
        if Lb["lufs"] is not None and Lv["lufs"] is not None:
            gap = Lv["lufs"] - Lb["lufs"]
            report["voice_minus_bed_db"] = round(gap, 1)
            lines.append(f"music bed: {Lb['lufs']} LUFS -> {gap:.1f} dB under the voice (target 13 to 16)")
            if gap < 12:
                warns.append(f"music only {gap:.1f} dB under the voice: lower --bed-gain by {14 - gap:.0f} dB")
    if Lf["true_peak"] is not None and Lf["true_peak"] > -1.0:
        warns.append(f"true peak {Lf['true_peak']} dBTP above -1: lower --limit-db")
    if Lf["lufs"] is not None and abs(Lf["lufs"] - a.voice_target) > 2:
        warns.append(f"final loudness {Lf['lufs']} LUFS is far from {a.voice_target}")
    report["warnings"] = warns
    save_json(report, out.with_suffix(".report.json"))
    print(f"wrote {out}")
    for l in lines:
        print("  " + l)
    for w in warns:
        print("  WARNING: " + w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
