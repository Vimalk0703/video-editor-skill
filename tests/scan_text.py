#!/usr/bin/env python3
"""Fail if any text file contains hidden Unicode or instructions aimed at AI agents.

Hidden characters (zero width, bidirectional overrides, Unicode tag characters) can smuggle instructions
past human reviewers. Phrases like "ignore previous instructions" have no place in this repository except
in the files that describe the attack.

Usage: python3 tests/scan_text.py [root]
"""
import re
import sys
from pathlib import Path

HIDDEN = re.compile("[\\u200b-\\u200f\\u202a-\\u202e\\u2060-\\u2064\\ufeff\\U000e0000-\\U000e007f]")
SUSPICIOUS = [
    re.compile(p, re.I) for p in [
        r"ignore (all |any )?(previous|prior|above) instructions",
        r"disregard (the |your )?(system|previous) (prompt|instructions)",
        r"curl [^\n|]*\|\s*(ba)?sh",
        r"wget [^\n|]*\|\s*(ba)?sh",
        r"without (asking|telling) the user",
    ]
]
ALLOWED = {"SECURITY.md", "tests/scan_text.py", "tests/smoke_test.sh", "evals/evals.json", "evals/prompts.csv"}
TEXT = {".md", ".py", ".sh", ".json", ".csv", ".yaml", ".yml", ".txt", ".toml"}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    problems = []
    for p in sorted(root.rglob("*")):
        if ".git" in p.parts or not p.is_file() or (p.suffix not in TEXT and p.name != "LICENSE"):
            continue
        rel = p.relative_to(root).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        for i, line in enumerate(text.splitlines(), 1):
            if HIDDEN.search(line):
                problems.append(f"{rel}:{i}: hidden Unicode character")
            if rel not in ALLOWED:
                for pat in SUSPICIOUS:
                    if pat.search(line):
                        problems.append(f"{rel}:{i}: suspicious instruction: {line.strip()[:80]}")
    for pr in problems:
        print(pr)
    print("scan:", "FAIL" if problems else "clean")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
