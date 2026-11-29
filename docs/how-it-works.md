# How it works

The agent cannot watch or hear video. So the skill turns a video into things an agent can read and
measure, and turns the agent's decisions back into a video.

## The pipeline

```
 raw video
    |
    v
 look.py ........ specs, contact sheet, ruled frame, loudness, embedded subtitles
 transcribe.py .. word level transcript (cached)            ----> understand + intake questions
    |                                                              (agent asks, you answer)
    v
 pauses.py ...... real speech from the audio envelope -> keep ranges (you or the agent trims slips)
 cut.py ......... frame exact cuts, 30 ms fades, timeline.json (source time -> output time)
    |
    v
 space.py ....... where the person is, free zones inside the platform safe zone
 matte.py ....... person matte so the speaker can stand in front of graphics
 graphics ....... HTML + GSAP compositions rendered with HyperFrames to transparent video
    |
    v
 make_sfx.py .... synthesized SFX kit
 mix.py ......... voice chain, SFX aligned on their peaks, ducked music, measured stems
 captions.py .... word timed captions in output time, name fixes, safe position
 compose.py ..... base -> graphics -> person -> captions -> audio
    |
    v
 qa.py .......... size, fps, loudness, true peak, black/frozen/silent checks, safe zone sheets
 deliver.py ..... copy under the chat size limit
```

## Why it is built this way

- **Text and numbers, not vibes.** Every cut comes from word times and the audio envelope, every graphic
  from a measured box, every mix decision from LUFS. An agent can reason precisely about those.
- **Ask, then act.** The creator knows what the footage cannot say: audience, taste, what must stay
  visible. One round of well built multiple choice questions beats ten rounds of revisions.
- **Progressive disclosure.** `SKILL.md` is short: the workflow, the hard rules and a map. Details live in
  `references/` and are read only when needed, so the agent's context stays free for your footage.
- **Scripts for fragile steps.** Frame accurate cutting, sample exact audio joins, loudness measurement
  and caption timing are easy to get subtly wrong. Those are scripts, not instructions.
- **Freedom where taste matters.** Graphic design, surprise moments and story structure are guidance, so
  each video gets its own visuals instead of a template.
- **Verify before showing.** The agent checks its own render against a rubric, up to three fix passes,
  then reports what is left.

## The `edit/` folder

```
edit/
  look/            specs.json, contact.jpg, frame.png, subtitles.srt
  transcripts/     <name>.json (words), <name>.txt (phrases)
  plan.md          intake answers and the beat sheet
  ranges.json      keep ranges
  base.mp4         the cut, no graphics
  base.voice.wav   lossless voice for mixing
  timeline.json    source time -> output time
  space.json/.jpg  person, head and free zones
  matte.mp4        person matte (optional)
  graphics/        one folder per composition, SHARED.md for the art direction
  overlays.json    which render goes where and when
  sfx/, cues.json  sound kit and placements
  mix.wav, stems/  final mix and measured stems
  captions.ass     captions
  final.mp4        master
  final_chat.mp4   small copy
  qa/              sheet.jpg, hook.jpg, report.json
```

Your original files are never modified.

## Files in the skill

- `SKILL.md`: the workflow and hard rules the agent follows.
- `references/`: intake bank, editing craft, layouts, motion graphics, captions, sound, quality bar,
  delivery, style profile, troubleshooting.
- `scripts/`: see [scripts reference](scripts.md).
- `assets/style-profile.template.md`: start your own profile.
- `agents/openai.yaml`: display name and default prompt for Codex.
