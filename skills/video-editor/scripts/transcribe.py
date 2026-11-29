#!/usr/bin/env python3
"""Word level transcript of a video, cached, in any language.

Writes <out>/<name>.json  {"language", "words": [{"w","s","e","p"}], ...}   (s/e in source seconds)
       <out>/<name>.txt   phrase lines "[012.40-015.10] text" for fast reading

Engines:
  faster-whisper (pip install faster-whisper)  default, word timestamps, 99 languages
  --from-srt FILE                              no ASR: approximate word times from a subtitle file
                                               (good for planning; refine cut edges with pauses.py)

Usage:
  python3 transcribe.py <video> --out edit/transcripts [--lang en|ta|hi|auto] [--model medium]
                       [--vocab "LangChain, LlamaIndex, Vimal"] [--chunk 600]
  python3 transcribe.py <video> --out edit/transcripts --from-srt edit/look/subtitles.srt
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, ensure_dir, need, probe, save_json  # noqa: E402

SR = 16000


def cache_key(video: Path, model: str, lang: str, vocab: str) -> str:
    st = video.stat()
    raw = f"{video.name}|{st.st_size}|{int(st.st_mtime)}|{model}|{lang}|{vocab}"
    return hashlib.sha1(raw.encode()).hexdigest()[:16]


def load_audio(video: Path):
    import numpy as np
    need("ffmpeg")
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True)
    if p.returncode != 0:
        die("could not decode audio: " + p.stderr.decode()[-400:])
    return np.frombuffer(p.stdout, dtype=np.float32)


def quiet_split_points(audio, chunk_s: float):
    """Split points near every chunk_s seconds, moved to the quietest 50 ms within +-5 s."""
    import numpy as np
    n = len(audio)
    hop = int(0.05 * SR)
    frames = len(audio) // hop
    if frames == 0:
        return [0, n]
    rms = np.sqrt(np.mean(audio[: frames * hop].reshape(frames, hop) ** 2, axis=1) + 1e-12)
    pts = [0]
    t = chunk_s
    while t * SR < n - 5 * SR:
        lo, hi = int((t - 5) / 0.05), int((t + 5) / 0.05)
        lo, hi = max(lo, 0), min(hi, frames)
        best = lo + int(np.argmin(rms[lo:hi]))
        pts.append(best * hop)
        t = best * hop / SR + chunk_s
    pts.append(n)
    return pts


def run_whisper(video: Path, model_name: str, lang: str, vocab: str, chunk: float):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        die("faster-whisper is not installed. pip install faster-whisper   "
            "(or use --from-srt with the embedded subtitles for approximate timing)")
    audio = load_audio(video)
    model = WhisperModel(model_name, device="auto", compute_type="int8")
    language = None if lang in ("auto", "") else lang
    pts = quiet_split_points(audio, chunk) if chunk and len(audio) > chunk * SR * 1.2 else [0, len(audio)]
    words, detected = [], None
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        off = a / SR
        segs, info = model.transcribe(audio[a:b], language=language, word_timestamps=True,
                                      initial_prompt=(vocab or None), vad_filter=False,
                                      condition_on_previous_text=False, beam_size=5)
        detected = detected or info.language
        for seg in segs:
            for w in seg.words or []:
                txt = w.word.strip()
                if txt:
                    words.append({"w": txt, "s": round(w.start + off, 3), "e": round(w.end + off, 3),
                                  "p": round(float(w.probability), 3)})
        print(f"  chunk {i + 1}/{len(pts) - 1} done ({b / SR:.0f} s)", file=sys.stderr)
    return words, detected


def srt_time(s: str) -> float:
    h, m, rest = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest)


def from_srt(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    words = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in block.strip().splitlines() if l.strip()]
        tl = next((l for l in lines if "-->" in l), None)
        if not tl:
            continue
        s, e = [srt_time(x.strip().split()[0]) for x in tl.split("-->")]
        body = " ".join(lines[lines.index(tl) + 1:])
        body = re.sub(r"<[^>]+>|\{[^}]+\}", "", body)
        toks = body.split()
        if not toks:
            continue
        total = sum(len(t) + 1 for t in toks)
        t = s
        for tok in toks:
            d = (e - s) * (len(tok) + 1) / total
            words.append({"w": tok, "s": round(t, 3), "e": round(t + d * 0.92, 3), "p": 0.0})
            t += d
    return words


def pack(words, gap=0.5, max_len=90):
    lines, cur = [], []
    for w in words:
        if cur and (w["s"] - cur[-1]["e"] >= gap or sum(len(x["w"]) + 1 for x in cur) > max_len):
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return "\n".join(f"[{l[0]['s']:07.2f}-{l[-1]['e']:07.2f}] " + " ".join(x["w"] for x in l) for l in lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/transcripts")
    ap.add_argument("--lang", default="auto", help="language code (en, ta, hi, es...) or auto")
    ap.add_argument("--model", default="medium", help="faster-whisper model: small, medium, large-v3")
    ap.add_argument("--vocab", default="", help="names and jargon to bias spelling, comma separated")
    ap.add_argument("--chunk", type=float, default=600, help="split long audio into slices of this many seconds")
    ap.add_argument("--from-srt", default=None, help="approximate words from a subtitle file instead of ASR")
    ap.add_argument("--force", action="store_true", help="ignore the cache")
    a = ap.parse_args()

    video = Path(a.video).resolve()
    if not video.exists():
        die(f"not found: {video}")
    out = ensure_dir(a.out)
    name = video.stem
    jpath, tpath = out / f"{name}.json", out / f"{name}.txt"
    engine = "srt" if a.from_srt else f"faster-whisper:{a.model}"
    key = cache_key(video, engine, a.lang, a.vocab)

    if jpath.exists() and not a.force:
        try:
            old = json.loads(jpath.read_text(encoding="utf-8"))
            if old.get("cache_key") == key:
                print(f"cached: {jpath} ({len(old['words'])} words)")
                return 0
        except Exception:
            pass

    info = probe(video)
    if a.from_srt:
        words, lang = from_srt(Path(a.from_srt)), a.lang
        approx = True
    else:
        print(f"transcribing {video.name} ({info['duration']:.0f} s) with {engine} ...", file=sys.stderr)
        words, lang = run_whisper(video, a.model, a.lang, a.vocab, a.chunk)
        approx = False
    data = {"source": str(video), "engine": engine, "language": lang, "approximate": approx,
            "duration": info["duration"], "cache_key": key, "vocab": a.vocab, "words": words}
    save_json(data, jpath)
    tpath.write_text(pack(words) + "\n", encoding="utf-8")
    low = sum(1 for w in words if 0 < w["p"] < 0.5)
    print(f"wrote {jpath} and {tpath}: {len(words)} words, language {lang}"
          + (f", {low} low confidence words (check names)" if low else "")
          + (" (approximate times from subtitles)" if approx else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
