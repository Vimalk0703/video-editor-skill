# Scripts reference

All scripts live in `skills/video-editor/scripts/`, run with `python3`, take `--help`, never modify your
input files, and write under `edit/` by default. Only ffmpeg and numpy are required; other dependencies
are noted.

| Script | Purpose | Needs |
|---|---|---|
| `check_env.py` | what is installed, what is missing, install hints for your OS | |
| `look.py` | quick look: specs, contact sheet, ruled frame, loudness, embedded subtitles | |
| `transcribe.py` | word level transcript in any language, cached; or approximate from subtitles | faster-whisper (or `--from-srt`) |
| `pauses.py` | speech islands from the audio envelope, keep ranges without long pauses | |
| `retakes.py` | compare adjacent speech ranges and optionally omit confident false starts | transcript JSON |
| `layers3d.py` | render a rotating three-layer stack with transparent background | FFmpeg qtrle |
| `cut.py` | frame exact cutting and joining, canvas conform, HDR tone map, timeline | |
| `space.py` | head box, person box, free zones inside the safe zone | OpenCV, MediaPipe recommended |
| `matte.py` | person matte video for putting the speaker in front of graphics | OpenCV, MediaPipe |
| `make_sfx.py` | synthesize 17 sound effects, no licences needed | |
| `mix.py` | voice chain, SFX on their peaks, ducked bed, auto levels, measured report | |
| `captions.py` | word pop, plain, box or sentence captions in output time | |
| `compose.py` | composite base, graphics, matte, captions, audio; or swap audio only | |
| `qa.py` | measured checks and review sheets; exit code 1 on blocking failures | |
| `deliver.py` | two pass encode under a size limit | |
| `learn.py` | the personal layer: stated rules, logged corrections, auto promotion, forget, progress | |
| `tips.py` | two or three footage tips for the next recording, from what was measured | |
| `preview_layouts.py` | layout options drawn on a frame of the user's own video | |

## Common commands

```bash
S=~/.claude/skills/video-editor/scripts      # or ~/.agents/skills/video-editor/scripts for Codex

python3 $S/look.py take.mp4 --out edit/look
python3 $S/transcribe.py take.mp4 --out edit/transcripts --lang auto --vocab "LangChain, Vimal"
python3 $S/pauses.py take.mp4 --words edit/transcripts/take.json --min-pause 0.35 --out edit/ranges.json
python3 $S/cut.py --ranges edit/ranges.json --size 1080x1920 --fps 30 --out edit/base.mp4
python3 $S/cut.py --timeline edit/timeline.json --map 12.3          # where does source 12.3 s land?
python3 $S/space.py edit/base.mp4 --out edit/space.json
python3 $S/matte.py edit/base.mp4 --out edit/matte.mp4
python3 $S/make_sfx.py --out edit/sfx
python3 $S/mix.py --voice edit/base.mp4 --cues edit/cues.json --bed song.mp3 --duck --end-hold 2 --out edit/mix.wav
python3 $S/captions.py --words edit/transcripts/take.json --timeline edit/timeline.json --size 1080x1920 \
    --font "Inter ExtraBold" --fontsize 78 --y 1450 --fixes edit/fixes.json --out edit/captions.ass
python3 $S/compose.py --base edit/base.mp4 --overlays edit/overlays.json --matte edit/matte.mp4 \
    --captions edit/captions.ass --fontsdir edit/fonts --audio edit/mix.wav --end-hold 2 --out edit/final.mp4
python3 $S/qa.py edit/final.mp4 --platform reels --expect-size 1080x1920 --out edit/qa
python3 $S/deliver.py edit/final.mp4 --max-mb 29 --out edit/final_chat.mp4
```

## File formats

`ranges.json`
```json
{"source": "/abs/take.mp4", "ranges": [{"start": 0.42, "end": 6.85}, {"start": 7.3, "end": 12.1, "focus_x": 0.4}]}
```

`cues.json` (times in output seconds; the sound's peak lands on `t`)
```json
[{"t": 0.05, "sfx": "subdrop"}, {"t": 2.04, "sfx": "pop", "gain_db": -2}, {"t": 5.1, "sfx": "/abs/custom.wav"}]
```

`overlays.json` (output seconds; graphics are full canvas transparent renders)
```json
[{"file": "edit/graphics/hook/render.mov", "start": 0, "duration": 4.8, "behind_person": true},
 {"file": "edit/graphics/logo.png", "start": 3, "duration": 40, "x": "W-w-60", "y": 260, "width": 140}]
```

`fixes.json`
```json
{"lang chain": "LangChain", "argument generation": "augmented generation"}
```

## Sound effects in the kit

whoosh, pop, tick, grains, unlock, ding, zap, type, coin, thud, subdrop, riser, glitch, shutter, buzz,
swipe, sparkle. What each is for: `references/sound.md`.

## Retakes and 3D

Run from the project folder with S set to the installed skill’s scripts folder.
Use the same source path as transcription and a single-speaker clip.

```bash
python3 "$S/retakes.py" --ranges edit/ranges.json --words edit/transcripts/take.json --out edit/review.json
python3 "$S/retakes.py" --ranges edit/ranges.json --words edit/transcripts/take.json --apply --out edit/clean.json
```

The first command only reports. The second removes a repeated prefix if the first island
has at least three distinct words, the second adds at least two words, the gap is at most
two seconds and timings are precise with confidence of at least 0.8. Sentence endings,
uncertain alignment and approximate subtitles inhibit removal. The retakes list preserves
the first range and decision. Review intent before passing the chosen plan to cut.py.
Use the original ranges for interviews, staged repeats and untrusted word timing.

```bash
python3 "$S/layers3d.py" --size 1080x1920 --fps 30 --seconds 2 --box 110,300,360 --out edit/layers.mov
```

The box is left, top and side in pixels on the final canvas. Choose a free area first.
Add {"file":"edit/layers.mov","start":1.0,"duration":2} to the compose.py overlay array.
It produces a transparent animated layer diagram. It does not reconstruct a room or track a camera.
