# Changelog

## 1.1.0 (2026-11-29)

- First video onboarding: six plain language questions create the style profile.
- Beginner mode: intake options in plain words, drawn on a frame of the creator's own video
  (`preview_layouts.py`).
- Learns each creator's style: stated preferences become rules at once; a correction repeated in two
  videos becomes a rule automatically; every rule has an id and can be forgotten (`learn.py`).
- Footage tips for the next recording (`tips.py`) and per video progress stats.
- Learning cannot be poisoned from video content: source checks, a refusal list, and new evals.
- New docs: how the skill learns your style.

## 1.0.0 (2026-11-29)

First public release.

- Workflow: quick look, understand, intake questions, beat sheet, cut, graphics, sound, captions,
  compose, quality check, deliver, style profile.
- 13 scripts: check_env, look, transcribe, pauses, cut, space, matte, make_sfx, mix, captions,
  compose, qa, deliver.
- References: intake bank, craft, layouts (including surface as screen), motion graphics and surprise
  moments, captions, sound, quality bar, delivery, style profile, troubleshooting.
- Evals: trigger prompts with negative controls, output evals (including prompt injection), rubric schema.
- Security: untrusted content rules, sanitised captions and overlay values, pinned and hash checked model
  download, CI scan for hidden Unicode.
- Install for Claude Code and Codex via script, agent instructions or Claude Code plugin.
