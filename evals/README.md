# Evals for the video-editor skill

A skill is a prompt. Without tests you cannot tell whether a change made it better or just different.
This folder follows two public guides: OpenAI's "Testing Agent Skills Systematically with Evals" and the
Agent Skills guide "Evaluating skill output quality". The idea in one line: run the agent, record what
happened, score it against a small set of rules, compare against a baseline.

## What success means (decided before writing the skill)

| Kind | Must hold |
|---|---|
| Outcome | final video at the right size, fps and loudness; chat copy under the size limit |
| Process | looked before asking, asked before editing (unless autopilot), checked before delivering |
| Style | hook moves at once, graphics explain, face and must-see things clear, sound under voice, names right |
| Efficiency | transcript cached, stills previewed before renders, no repeated failing commands |

## 1. Trigger evals: does the skill load when it should, and only then?

`prompts.csv` has explicit, implicit and contextual prompts that should load the skill, plus negative
controls (neighbouring requests: make a video from scratch, write a script, a thumbnail, a caption,
transcribe only) that should not. Add a row every time you see a miss or a false trigger.

Codex:
```bash
while IFS=, read -r id should kind prompt; do
  [ "$id" = id ] && continue
  codex exec --json --sandbox read-only "$prompt" > "runs/$id.jsonl" 2>/dev/null
done < evals/prompts.csv
# A run triggered the skill if its trace reads skills/video-editor/SKILL.md.
grep -l "video-editor/SKILL.md" runs/*.jsonl
```

Claude Code: start a fresh session per prompt (`claude -p "<prompt>" --output-format stream-json`) and
check whether the trace loads the skill.

## 2. Output evals: is the edit good?

`evals.json` lists realistic tasks with assertions (process, outcome, style). Put your own short test
clips in `evals/files/` (they are personal footage, so they are not committed). For each eval:

1. Run it **with** the skill and **without** it (or with the previous version: `cp -r` a snapshot first),
   each in a clean session, saving outputs to `workspace/iteration-N/<eval-id>/{with_skill,without_skill}/`.
2. Deterministic checks first: `python3 skills/video-editor/scripts/qa.py <final.mp4> --expect-size
   1080x1920 --expect-fps 30` exits 1 on any blocking failure.
3. Rubric checks: give a fresh agent the QA sheets, the plan, the delivery note and
   `skills/video-editor/references/quality-bar.md`, and require output that matches
   `rubric.schema.json` (for Codex: `codex exec --output-schema evals/rubric.schema.json -o grade.json`).
4. Record PASS or FAIL per assertion with evidence. No evidence, no pass.
5. Compare pass rates, time and tokens between the two configurations.

## 3. Iterate

- Assertions that pass with and without the skill test nothing: replace them.
- Assertions that pass only with the skill show where it adds value: keep those instructions.
- Every real failure from a real edit becomes a new eval, so fixed behaviour stays fixed.
- Prefer removing instructions to adding them when results plateau. Explain the why in instructions
  rather than shouting rules.
