#!/usr/bin/env python3
"""Build an .ass caption file from a word level transcript, in OUTPUT time.

Styles:
  word-pop  1 to 3 words per cue, spoken word highlighted with a small pop (short form default)
  plain     same grouping, no highlight
  box       text on a rounded box (busy backgrounds)
  sentence  one or two lines of up to --max-chars, calm long form

Usage:
  python3 captions.py --words edit/transcripts/x.json --timeline edit/timeline.json --size 1080x1920 \
      --font "Inter ExtraBold" --fontsize 78 --y 1450 --fixes edit/fixes.json --out edit/captions.ass
Options: --words-per-cue 2 --max-chars 18 --case natural|upper|lower --active "#FFD23F"
         --emphasis edit/emphasis.json ({"LangChain": "#A9C8FF"}) --windows edit/windows.json
         ([{"start": 12.0, "end": 20.5, "y": 885}])  --pop 12  --outline 7  --shadow 2
fixes.json maps misheard text to correct text; keys may be phrases: {"lang chain": "LangChain"}.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, load_json, parse_size  # noqa: E402

PUNCT_END = re.compile(r"[.!?;:,]$")


def norm(s):
    return re.sub(r"[^\w']+", "", s.lower())


def ass_color(hex_):
    h = hex_.lstrip("#")
    if len(h) != 6:
        die(f"colour must be #RRGGBB, got {hex_}")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()


def to_output_time(words, timeline):
    if not timeline:
        return [dict(w) for w in words]
    segs = timeline["segments"]
    out = []
    for w in words:
        mid = (w["s"] + w["e"]) / 2
        for seg in segs:
            if seg["src_start"] <= mid <= seg["src_end"]:
                s = max(w["s"], seg["src_start"]) - seg["src_start"] + seg["out_start"]
                e = min(w["e"], seg["src_end"]) - seg["src_start"] + seg["out_start"]
                out.append({**w, "s": round(s, 3), "e": round(max(e, s + 0.05), 3)})
                break
    return out


def apply_fixes(words, fixes):
    if not fixes:
        return words
    rules = sorted(((k.split(), v) for k, v in fixes.items()), key=lambda kv: -len(kv[0]))
    out, i = [], 0
    while i < len(words):
        hit = None
        for keys, val in rules:
            n = len(keys)
            if i + n <= len(words) and [norm(w["w"]) for w in words[i:i + n]] == [norm(k) for k in keys]:
                hit = (n, val)
                break
        if not hit:
            out.append(words[i]); i += 1
            continue
        n, val = hit
        span = words[i:i + n]
        trail = re.search(r"[^\w']+$", span[-1]["w"])
        toks = val.split()
        s, e = span[0]["s"], span[-1]["e"]
        step = (e - s) / max(len(toks), 1)
        for j, tok in enumerate(toks):
            txt = tok + (trail.group(0) if trail and j == len(toks) - 1 else "")
            out.append({**span[0], "w": txt, "s": round(s + j * step, 3), "e": round(s + (j + 1) * step, 3)})
        i += n
    return out


def group(words, per_cue, max_chars, gap_break, sentence):
    cues, cur = [], []
    for w in words:
        if cur:
            gap = w["s"] - cur[-1]["e"]
            text_len = sum(len(x["w"]) + 1 for x in cur) + len(w["w"])
            limit_words = 99 if sentence else per_cue
            if (gap >= gap_break or len(cur) >= limit_words or text_len > max_chars
                    or PUNCT_END.search(cur[-1]["w"])):
                cues.append(cur); cur = []
        cur.append(w)
    if cur:
        cues.append(cur)
    return cues


def case(s, mode):
    return s.upper() if mode == "upper" else s.lower() if mode == "lower" else s


def clean(s):
    """Caption text is untrusted (it comes from speech or subtitle files). Strip anything that could
    become an ASS override tag, a line break or a new event line."""
    s = re.sub(r"[\x00-\x1f\x7f]", " ", s)
    return s.replace("{", "(").replace("}", ")").replace("\\", "/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--words", required=True)
    ap.add_argument("--timeline", default=None)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--style", choices=["word-pop", "plain", "box", "sentence"], default="word-pop")
    ap.add_argument("--font", default="Inter ExtraBold")
    ap.add_argument("--fontsize", type=int, default=78)
    ap.add_argument("--y", type=int, default=None, help="vertical centre of the caption (default 75%% of height)")
    ap.add_argument("--words-per-cue", type=int, default=2)
    ap.add_argument("--max-chars", type=int, default=18)
    ap.add_argument("--gap-break", type=float, default=0.3)
    ap.add_argument("--case", choices=["natural", "upper", "lower"], default="natural")
    ap.add_argument("--color", default="#FFFFFF")
    ap.add_argument("--active", default="#FFD23F")
    ap.add_argument("--outline-color", default="#000000")
    ap.add_argument("--box-color", default="#111111")
    ap.add_argument("--outline", type=float, default=7)
    ap.add_argument("--shadow", type=float, default=2)
    ap.add_argument("--pop", type=float, default=12, help="percent scale pop on the active word (0 = off)")
    ap.add_argument("--hold", type=float, default=0.25, help="seconds a cue lingers after its last word")
    ap.add_argument("--min-dur", type=float, default=0.4)
    ap.add_argument("--fixes", default=None)
    ap.add_argument("--emphasis", default=None, help='json {"word": "#RRGGBB"} always tinted')
    ap.add_argument("--windows", default=None, help='json [{"start","end","y"}] position overrides')
    ap.add_argument("--out", default="edit/captions.ass")
    a = ap.parse_args()

    W, H = parse_size(a.size)
    if re.search(r"[,\n\r{}]", a.font):
        die("font name may not contain commas, braces or line breaks")
    y_default = a.y if a.y is not None else int(H * 0.75)
    data = load_json(a.words)
    words = data["words"] if isinstance(data, dict) else data
    timeline = load_json(a.timeline) if a.timeline else None
    words = to_output_time(words, timeline)
    words = apply_fixes(words, load_json(a.fixes) if a.fixes else {})
    emph = {norm(k): v for k, v in (load_json(a.emphasis) if a.emphasis else {}).items()}
    windows = load_json(a.windows) if a.windows else []
    sentence = a.style == "sentence"
    max_chars = a.max_chars if not sentence else max(a.max_chars, 42)
    cues = group(words, a.words_per_cue, max_chars, a.gap_break, sentence)

    def y_at(t):
        for w in windows:
            if w["start"] <= t < w["end"]:
                return int(w["y"])
        return y_default

    border = 3 if a.style == "box" else 1
    back = ass_color(a.box_color) if a.style == "box" else "&H80000000"
    outline_col = ass_color(a.box_color) if a.style == "box" else ass_color(a.outline_color)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{a.font},{a.fontsize},{ass_color(a.color)},{ass_color(a.active)},{outline_col},{back},0,0,0,0,100,100,0,0,{border},{a.outline if a.style != 'box' else 14},{a.shadow},5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def ts(t):
        t = max(t, 0)
        h, r = divmod(t, 3600); m, s = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"

    def word_txt(w, active):
        txt = clean(case(w["w"], a.case))
        col = emph.get(norm(w["w"]))
        if active and a.style == "word-pop":
            pop = ""
            if a.pop:
                sc = 100 + a.pop
                pop = f"\\fscx{sc:.0f}\\fscy{sc:.0f}\\t(0,110,\\fscx100\\fscy100)"
            return f"{{\\c{ass_color(a.active)}{pop}}}{txt}{{\\r}}"
        if col:
            return f"{{\\c{ass_color(col)}}}{txt}{{\\r}}"
        return txt

    lines = []
    for ci, cue in enumerate(cues):
        start = cue[0]["s"]
        nxt = cues[ci + 1][0]["s"] if ci + 1 < len(cues) else None
        end = max(cue[-1]["e"] + a.hold, start + a.min_dur)
        if nxt is not None:
            end = min(end, nxt)
        pos = f"{{\\an5\\pos({W // 2},{y_at(start)})}}"
        if a.style == "word-pop":
            for wi, w in enumerate(cue):
                s = w["s"] if wi else start
                e = cue[wi + 1]["s"] if wi + 1 < len(cue) else end
                if e <= s:
                    continue
                text = " ".join(word_txt(x, xi == wi) for xi, x in enumerate(cue))
                lines.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{pos}{text}")
        else:
            text = " ".join(word_txt(x, False) for x in cue)
            if sentence and len(text) > 42:
                ws = text.split(" ")
                half = len(ws) // 2
                text = " ".join(ws[:half]) + "\\N" + " ".join(ws[half:])
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{pos}{text}")

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {a.out}: {len(cues)} cues from {len(words)} words ({a.style}, font '{a.font}' {a.fontsize}px, "
          f"y {y_default}). Check a rendered frame: a wrong font name falls back silently.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
