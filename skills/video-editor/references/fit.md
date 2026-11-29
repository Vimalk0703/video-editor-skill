# Fit and intensity

Read at step 3. The goal: tell the creator early and plainly when their footage plays to this skill's
strengths and when it does not, then pick how much editing the video actually wants. A weak result
delivered quietly is worse than an honest "this part is not a strength yet".

## Contents
- How the skill works, and why that sets its limits
- Fit by kind of video
- What it does not do
- Choosing the intensity
- How to say it

## How the skill works, and why that sets its limits

You find cuts from **speech** (word times and the audio envelope), place graphics from **measured
space** around a person, and judge the mix by **numbers**, because you cannot watch or listen. So the
skill is strongest where a person talks to camera, and weakest where the story is carried by pictures,
music or several cameras.

Status words, used honestly:
- **Designed for**: the workflow was built around it. Still say "check the result" on a first edit.
- **Works with caveats**: usable, with named limits.
- **Not a fit yet**: no real support; say so and offer the closest useful thing.
- **Untested**: might work; nobody has checked. Never call untested things impossible.

## Fit by kind of video

| Video | Status | Notes |
|---|---|---|
| Talking head, one take, short form | Designed for | The core case. |
| Presenter at a whiteboard, wall or screen | Designed for | Surface as screen, or keep the writing visible. |
| Tutorial with face and screen recording | Works with caveats | Cuts on speech work; zoom regions and highlight boxes are placed by you from frames, no cursor tracking. |
| Interview or podcast, one camera | Works with caveats | No automatic speaker detection; label speakers from the transcript and frames. Pick clips by reading the transcript. |
| Non English speech | Works with caveats | Transcription quality varies by language; check names and timing. Graphics can be in another language. |
| Daily vlog, many short clips | Works with caveats | `cut.py` joins several sources, but choosing the best moments across lots of footage is slow reading, and heavy graphics make vlogs feel over produced. Default to light touch. |
| Long video (10 minutes and more) | Works with caveats | Slow and token heavy. Use light touch, chapters, and graphics only on key moments. Say the expected time first. |
| Multi camera shoots (switching angles, separate audio recorder) | Not a fit yet | No sync or angle switching. Offer to edit one angle, or ask for a pre synced export. |
| Footage with little or no speech (travel, sports, gameplay without commentary, B-roll montages) | Not a fit yet | Cuts come from speech. Offer captions or titles on an edit the creator has cut, or a simple trim. |
| Music driven edits (cut to the beat, music videos, dance) | Not a fit yet | No beat detection. |
| Many videos a day, unattended | Not a fit yet | One video at a time with an agent reading it. Autopilot plus a good style profile makes each one faster, not free. |

## What it does not do

- Cinematic colour grading. It conforms size, frame rate and HDR to standard colour, nothing more.
- Stabilise shaky footage, remove heavy background noise or fix clipped audio. It flags these as tips.
- Generate new footage, voices or faces.
- Add trending or licensed commercial music. The creator adds those inside the app.
- Hear the result. It measures levels; the creator should listen once before posting.
- Run on a phone alone. It needs a computer with ffmpeg and Python (or a cloud agent with them).

## Choosing the intensity

| Intensity | What it means | Default for |
|---|---|---|
| Light touch | Trim start and end, cut long pauses and slips, clean the voice, captions if wanted, at most a title and an end card. | Vlogs, personal stories, casual updates, emotional or comedic delivery, long videos |
| Standard | Light touch plus a moving hook, graphics on the key beats, SFX tied to them. | Most explainers and tutorials |
| Full treatment | Standard plus a layout system, surprise moments, a continuous panel or surface as screen. | Dense explainers, launches, anything the creator flags as important |

Over editing is a real failure: if a viewer would notice the editing before the person, scale back.
A creator's leaning or explicit request always sets the intensity over these defaults.

## How to say it

One or two plain sentences before the intake, then move on. For example:

> "This is a 25 minute vlog from six clips. I can cut it cleanly and add captions in one pass (light
> touch). Picking the best moments across all clips will take a while, and I would keep graphics to a
> title and an end card so it still feels like you. Sound good?"

> "This is a two camera podcast. I can't switch between angles yet, so I'll edit the wide shot. If you
> export a synced version with the angles already chosen, I can do the rest."
