#!/usr/bin/env python3
"""Check SKILL.md frontmatter limits, line budget, and that every referenced file exists."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "video-editor" / "SKILL.md"
errors = []
text = SKILL.read_text(encoding="utf-8")
if not text.startswith("---\n"):
    errors.append("frontmatter must start on line 1")
fm = yaml.safe_load(text.split("---")[1])
name, desc = fm.get("name", ""), fm.get("description", "")
if not re.fullmatch(r"[a-z0-9-]{1,64}", name) or "claude" in name or "anthropic" in name:
    errors.append(f"bad name {name!r}")
if not desc or len(desc) > 1024 or "<" in desc:
    errors.append(f"description must be 1..1024 chars without angle brackets (got {len(desc)})")
lines = len(text.splitlines())
if lines > 500:
    errors.append(f"SKILL.md is {lines} lines; keep it under 500")
for ref in set(re.findall(r"\]\(((?:references|assets)/[^)]+)\)", text)):
    if not (SKILL.parent / ref).exists():
        errors.append(f"missing reference {ref}")
for script in set(re.findall(r"scripts/([\w]+\.py)", text)):
    if not (SKILL.parent / "scripts" / script).exists():
        errors.append(f"missing script {script}")
for e in errors:
    print("ERROR:", e)
print(f"skill '{name}': {len(desc)} char description, {lines} lines:", "FAIL" if errors else "ok")
sys.exit(1 if errors else 0)
