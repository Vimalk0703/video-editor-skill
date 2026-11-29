# Where it is strong, and where it is not (yet)

Honest is more useful than impressive. This page lists what the skill was built for, what works with
limits, and what it does not do. The editor reads the same list (`skills/video-editor/references/fit.md`)
and tells you up front when your video is a weak spot, instead of quietly doing a poor job.

**Status words**
- **Designed for**: the workflow was built around it.
- **Works with caveats**: usable, with the limits named.
- **Not a fit yet**: no real support today.
- **Untested**: nobody has checked. That is not the same as "cannot".

## Why the limits are where they are

The editor cannot watch or listen. It reads a word level transcript, looks at still frames, and measures
loudness. So it is strongest when a person talks to camera, and weakest when the story is carried by
pictures, music or several cameras.

## By kind of video

| Video | Status | What to expect |
|---|---|---|
| Talking head, one take, Reels / Shorts / TikTok | Designed for | The core case. |
| Presenter at a whiteboard, wall or screen | Designed for | Uses the board as a screen, or keeps your writing fully visible. |
| Tutorial with your face and a screen recording | Works with caveats | Cuts and captions work. Zooms and highlight boxes are placed from frames; there is no cursor tracking. |
| Interview or podcast, one camera | Works with caveats | No automatic speaker detection. Clips are chosen by reading the transcript. |
| Speech in languages other than English | Works with caveats | Quality depends on the language. Check names and timing. |
| Daily vlog with many clips | Works with caveats | It can join several clips, but finding the best moments across lots of footage is slow, and it defaults to a light touch so the vlog still feels like you. |
| Long videos (10 minutes and more) | Works with caveats | Slow and costly in agent time. Light touch and chapters are recommended. |
| Multi camera (switching angles, separate audio recorder) | Not a fit yet | No syncing or angle switching. Export a synced cut first, or it edits one angle. |
| Little or no speech (travel, sports, gameplay without commentary) | Not a fit yet | Cuts come from speech. It can add titles and captions to a cut you made. |
| Edits cut to music (music videos, dance, montages) | Not a fit yet | No beat detection. |
| Many videos a day, unattended | Not a fit yet | One video at a time. Autopilot and a good style profile make each faster, not free. |

## What it does not do

- Cinematic colour grading (it only standardises size, frame rate and HDR colour).
- Stabilise shaky footage, remove heavy noise, or repair clipped audio. It tells you how to record better.
- Generate footage, voices or faces.
- Add trending or commercial music. Add those inside Instagram, TikTok or YouTube.
- Listen to the result. It measures levels; give the final video one listen before posting.
- Run on a phone alone. It needs a computer with ffmpeg and Python, or a cloud agent with them.

## Not tested yet

These are honest unknowns, not known failures:
- Windows end to end (the scripts are cross platform, the install script is for macOS and Linux).
- Long 4K 60 fps sources.
- HyperFrames rendering on every agent host.

## Over editing

More graphics is not a better edit. The skill picks an intensity for each video (light touch, standard,
full treatment), checks that the person is still the main thing on screen, and you can always say
"lighter" or "keep it simple" and it becomes a leaning if you say it twice.

## Found a gap?

Open an issue with the kind of video and what happened. Every real failure becomes a test case, and
this page shrinks as the skill improves.
