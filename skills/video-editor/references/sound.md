# Sound

Bad audio makes people leave faster than a soft shot. The voice is the priority; everything else sits
under it. You cannot hear, so you measure.

## Contents
- Hierarchy and targets
- Voice chain
- SFX: vocabulary and rules
- Music beds
- Measuring and reporting
- Licences

## Hierarchy and targets

| Layer | Target (integrated loudness) |
|---|---|
| Final mix | about -14 LUFS, true peak at or below -1 dBTP |
| Voice | the loudest layer, about -14 LUFS on its own |
| SFX stem | about 18 to 24 dB under the voice; individual peaks 12 to 18 dB under the voice peaks |
| Music bed under speech | 13 to 16 dB under the voice for creator reels, 20+ dB for dense tutorials |
| Music alone (intro, outro, no speech) | can rise to 6 to 10 dB under the voice level |

Slightly hotter SFX are fine in the hook. Never let any single effect or the end card music jump above
the voice.

## Voice chain

`mix.py` applies: high pass at 70 to 80 Hz (rumble), gentle compression (ratio about 3:1, fast attack,
150 ms release), gain to about -14 LUFS, a limiter with auto level turned off (ffmpeg `alimiter`
defaults to `level=enabled`, which pushes the output back up to 0 dBFS and undoes the staging).

## SFX: vocabulary and rules

The synthesized kit from `make_sfx.py` (no licence needed):

| Sound | Use on |
|---|---|
| whoosh | scene changes, layout switches, a card flying in |
| pop | a card, chip or logo landing |
| tick | each item in a list |
| grains | a row of many items appearing |
| unlock | a section tab lighting up, a step completed |
| ding | a payoff, a correct answer, a checkmark |
| zap | a scan, a token travelling, "fast" |
| type | text being typed in a UI |
| coin | money, cost |
| thud | failure, "messy", something falling |
| subdrop | the hook's first hit, a big reveal (once) |
| riser | the build before a reveal (end it on the reveal) |
| glitch | "broken", "crash", an error state |
| shutter | a freeze frame or screenshot |
| buzz | wrong answer, rejected |

Rules:
- Every effect is tied to something the viewer sees. No effect on a jump cut alone.
- Align the effect's peak (not its start) with the visible contact. `mix.py` does this from the file.
- Density: dense explainers carry 40 to 60 soft effects a minute when each matches an event; personality
  videos far fewer. When in doubt, fewer.
- Vary: do not use the same sound twice in a row for different meanings.

## Music beds

- The user's track first. Otherwise a licensed track (see Licences). Offer two moods when asked.
- Duck under speech (`--duck`): sidechain compression keyed by the voice, so the bed dips when the speaker
  talks and breathes in gaps.
- Fade the bed in over 0.5 s and out before the end card, instead of letting it decay under the CTA.
- For social platforms, many creators add music inside the app (licensed catalogue, better reach). Say so
  when the user wants a well known song: do not bake copyrighted music into the file.

## Measuring and reporting

`mix.py` prints, and you report at delivery:
- final integrated LUFS and true peak;
- voice minus SFX stem (dB), voice minus music stem (dB);
- any warning it raised (an effect peaking near the voice, a bed too loud).
Check sections too when the end card or hook has its own mix:
`ffmpeg -i final.mp4 -af ebur128=peak=true -f null -` prints momentary loudness over time.

## Licences

- Usable without asking: the synthesized kit, CC0 sounds, the user's own files.
- Usable with credit: CC BY music (for example Kevin MacLeod on incompetech.com, CC BY 4.0). Put the
  credit line in the delivery note for the post caption.
- Not usable in a deliverable: NC or ND licences in commercial work, ripped commercial songs.
