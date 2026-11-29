# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Audio drifts out of sync after many cuts | segments cut at non frame times | use `cut.py` (frame snapped ranges, audio trimmed to the frame count) |
| Click at every cut | no fades at joins | `cut.py` adds 30 ms fades; keep them |
| Transcript shows a word lasting several seconds | the recogniser swallowed a pause | trust `pauses.py` (audio envelope), not the word duration |
| Long file transcription stalls | very long audio in one pass | `transcribe.py --chunk 600` splits into slices |
| A filler cut leaves half a word | word times are 0.2 to 0.4 s loose | move the edge to the energy dip; transcribe the joined clip to confirm |
| Captions show the wrong font | font name mismatch or variable font | static TTF, pass `--fontsdir`, check a frame |
| Captions hidden behind graphics | captions burned before overlays | `compose.py` burns captions last |
| Overlay appears late or early | overlay not time shifted | `compose.py` shifts each overlay to its start; use output time |
| Overlay blacks out the video | graphic rendered without alpha | render transparent (ProRes 4444 or VP9 alpha) |
| Graphic misplaced | canvas mismatch | render graphics at the exact output width, height and fps |
| GSAP text changes never show in render | callbacks do not fire when seeking | stack elements and toggle opacity with `tl.set` |
| Render takes forever | software rendering on few CPUs | preview stills first, render in the background, one long composition at a time |
| Mix too quiet after limiter | `alimiter` auto level | `level=disabled` (mix.py does this) |
| Music swamps the voice | bed not ducked or too hot | `--duck`, lower `--bed-gain`, read the stem gap |
| Footage looks mirrored | front camera | ask the user; never flip by default |
| HDR source looks washed out | HLG or PQ colour | `cut.py` tone maps to Rec.709 when it detects HDR |
| Chat upload fails | file too large | `deliver.py --max-mb 29` |
