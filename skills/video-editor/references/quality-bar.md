# Quality bar

What a good output looks like, as checks you can run on your own render. Run `qa.py` for the measurable
ones, then look at its contact sheet, safe zone sheet and hook strip for the rest. A check passes only
with evidence (a number, a frame you looked at), never on assumption.

## Contents
- Must pass (blocking)
- Should pass (fix if you can)
- Taste (ask or flag)
- Delivery note checklist
- Roast prompt for a critic sub agent

## Must pass (blocking)

| Check | Evidence |
|---|---|
| Output is the agreed size, fps and roughly the agreed length | `qa.py` specs |
| Audio and video stay in sync to the end | no drift between last word and lips in the final frames; `cut.py` frame snapped |
| Loudness about -14 LUFS, true peak at or below -1 dBTP | `qa.py` / `mix.py` |
| SFX and music under the voice | `mix.py` stem gaps (SFX about 20 dB, bed 13 dB or more) |
| No graphic covers the face | safe zone sheet frames; `space.py` head box |
| What must stay visible stays visible | frames during the moments it is discussed |
| Nothing important in platform UI bands | safe zone sheet |
| Captions (if on): readable, correct, never hidden by graphics | sheet frames; proofread against subtitles |
| Product and people names spelled right everywhere | captions and graphics text |
| Footage orientation unchanged unless asked | first frame matches the source |
| No black, frozen or silent stretch that was not planned | `qa.py` detectors |
| Invented example values labelled "example" on screen | the frames where they appear |

## Should pass (fix if you can)

- **Hook**: something moves on frame 0; the promise is said and shown in the first 2 s; something new by
  second 3; the explanation starts by about second 5. Check the hook strip.
- Every graphic illustrates the line being spoken, starting about 0.15 s before its key word.
- One new element at a time; nothing appears and disappears in under 0.5 s unless it is an accent.
- Neighbouring beats use different layouts or visuals; no single card template repeated 4+ times.
- At least one surprise moment in a short video, tied to meaning (none in light touch edits).
- Not over edited: the person is still the main thing on screen; graphic count fits the chosen intensity.
- The creator's hard rules for this setup all hold; leanings followed unless a brief or the experiment
  set one aside (say which).
- No static stretch longer than about 6 to 8 s in short form (no cut, zoom or graphic change).
- Cuts do not clip words (listen proxy: transcribe a few joins if any look tight).
- The ending is clean: CTA, end card over a freeze, no reach for the camera.
- Colours and fonts consistent with the style profile or the chosen look.

## Taste (ask or flag)

- How loud the SFX feel, how busy the graphics feel, the music mood, the caption style.
- Flag these in "Please check" rather than guessing silently.

## Delivery note checklist

- [ ] What I changed (with numbers: seconds cut, number of graphics, number of SFX)
- [ ] What is illustrative
- [ ] Please check (unsure spellings, unverified claims, taste calls)
- [ ] Measured levels
- [ ] Where the files are
- [ ] New preferences offered for the style profile

## Roast prompt for a critic sub agent

Use for anything that will be published widely. Give a fresh agent the contact sheet, safe zone sheet,
hook strip, plan and this file:

```
You are a senior short form video editor reviewing a cut before it ships. Be blunt; praise is not useful.
Inputs: the frames, the plan, and the quality bar. Output:
1. A verdict in one line (ship, fix then ship, rework).
2. Ranked problems, each with a timecode, the evidence you saw, and why it costs viewers.
3. The five fixes to do first.
Judge against the quality bar first, then against what would make a viewer stop scrolling and stay.
```
