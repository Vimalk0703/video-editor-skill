# Contributing

Thanks for helping. This skill gets better from real edits, so the best contributions start with a real
video that went wrong.

## Good contributions

- **A failure you hit**, as an issue: the prompt, what the agent did, what you expected, and the QA
  sheets if you can share them. Better still, add it as a case in `evals/evals.json`.
- **A new layout or graphic pattern** that worked on real footage, added to the right reference file.
- **A script fix** with the smoke test still passing.
- **Better questions** for a video type in `references/intake.md`.

## Rules for changing the skill

1. Keep `SKILL.md` under 500 lines. Put detail in `references/`, linked directly from `SKILL.md`
   (one level deep, never reference to reference).
2. Explain the why. "Do X because Y tends to cause Z" works better than shouting rules.
3. Prefer removing instructions to adding them. If a rule does not change behaviour in the evals, cut it.
4. Fragile, exact steps become scripts. Taste stays as guidance.
5. Use one term per concept (style profile, intake, beat sheet, quality bar, free zones).
6. Plain ASCII text only. CI rejects hidden Unicode and instructions aimed at agents.
7. Scripts: standard library plus numpy where possible, argument lists to `subprocess` (never a shell),
   clear errors, `--help` on everything, outputs only under `edit/`.

## Releasing

Bump `version` in `.claude-plugin/plugin.json` and add a `CHANGELOG.md` entry with every release.
Plugin users only receive an update when the version changes.

## Where a change belongs

- `SKILL.md`: only what changes how every edit, for every creator, is done (workflow, precedence, hard
  rules, the map of which file to read when).
- `references/`: detail the agent reads at one step.
- `scripts/`: anything exact or fragile.
- A creator's `video-style.md`: their taste. Never put one creator's taste into the skill.
- `docs/limitations.md` and `references/fit.md`: update both when a limit is found or fixed.

## Before opening a pull request

```bash
python3 tests/scan_text.py .
python3 tests/validate_skill.py
bash tests/smoke_test.sh
```

For changes to `SKILL.md` or references, run the trigger and output evals with and without your change
(`evals/README.md`) and include the before and after pass counts.
