#!/usr/bin/env python3
"""Compare consecutive speech islands. Save a new cut plan, preserving the pause-only plan."""
import argparse
import unicodedata
from pathlib import Path

from _common import die, load_json, save_json


def tokens(words):
    # Preserve combining marks (including Tamil vowel signs), numbers and internal punctuation.
    return [unicodedata.normalize("NFC", w["w"]).casefold().strip(" \t.,!?;:…") for w in words]


def plan(data, transcript, apply=False):
    words = transcript["words"]
    ranges = data["ranges"]
    if not ranges:
        raise ValueError("no speech ranges")
    if Path(data["source"]).resolve() != Path(transcript["source"]).resolve():
        raise ValueError("transcript and ranges must refer to the same source")
    if any(r.get("source") or not 0 <= r["start"] < r["end"] <= data["source_duration"] for r in ranges):
        raise ValueError("use single-source pauses.py output")
    if any(a["end"] > b["start"] for a, b in zip(ranges, ranges[1:])):
        raise ValueError("ranges must be ordered and disjoint")
    precise = transcript.get("approximate") is False and transcript.get("engine") != "srt"
    groups = [[w for w in words if w["s"] < r["end"] and w["e"] > r["start"]] for r in ranges]
    keep, report = [], []
    for i, a in enumerate(ranges):
        keep.append(a)
        if i + 1 == len(ranges):
            break
        b = ranges[i+1]
        left, right = groups[i:i+2]
        phrase = tokens(left)
        if len(phrase) < 3 or not all(phrase) or phrase != tokens(right)[:len(phrase)]:
            continue
        # The creator may be repeating a complete line for emphasis. Only drop a
        # distinct, confident restart that continues beyond the unfinished prefix.
        safe = (precise and len(right) >= len(left) + 2 and len(set(phrase)) >= 3
                and b["start"] - a["end"] <= 2 and not a.get("check") and not b.get("check")
                and not left[-1]["w"].rstrip().endswith((".", "!", "?", "।", "…"))
                and all(r["start"] <= w["s"] < w["e"] <= r["end"] and w.get("p", 0) >= .8
                        for group, r in ((left, a), (right, b)) for w in group)
                and all(group[0]["s"] - r["start"] < .25 and r["end"] - group[-1]["e"] < .25
                        for group, r in ((left, a), (right, b))))
        drop = apply and safe
        if drop:
            keep.pop()
        report.append({"first": a, "next_start": b["start"],
                       "decision": "removed" if drop else "review",
                       "reason": "restarted phrase" if safe else "possible intentional repeat or uncertain timing"})
    duration = sum(r["end"] - r["start"] for r in keep)
    return dict(data, ranges=keep, retakes=report, kept_duration=round(duration, 3),
                saved_s=round(data["source_duration"] - duration, 3))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ranges", required=True)
    ap.add_argument("--words", required=True)
    ap.add_argument("--out", default="edit/clean.json")
    ap.add_argument("--apply", action="store_true", help="remove confident restarts, otherwise report only")
    args = ap.parse_args()
    if Path(args.out).exists():
        die("choose a fresh plan filename")
    try:
        result = plan(load_json(args.ranges), load_json(args.words), args.apply)
    except (KeyError, TypeError, ValueError) as exc:
        die(f"invalid input: {exc}")
    save_json(result, args.out)
    print(f"{len(result['retakes'])} candidates, {len(result['ranges'])} ranges kept. Check decisions in {args.out}")


if __name__ == "__main__":
    main()
