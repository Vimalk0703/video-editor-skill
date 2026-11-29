# Captions

Many viewers watch muted, so captions carry the hook. They also cover graphics and faces if placed
carelessly. Decide them per video at intake.

## Contents
- When to caption
- Styles
- Timing and grouping
- Placement
- Fixes and proofreading
- Fonts

## When to caption

- Default for short form speech in the viewer's language: on.
- Off when the user says so, when speech is in one language and the audience reads graphics in another
  (a common choice: speech in Tamil, Hindi or Spanish, graphics in English), or when the graphics already
  carry the words.
- Reading research (and every subtitle style guide) agrees: captions only help if they can be read in the
  time they are on screen. Short cues, big type, high contrast.

## Styles

Render 3 or 4 on a real frame as one grid image when the user has no preference, and let them pick.
- **Word pop** (short form default): 1 to 3 words per cue, natural case, heavy sans (Inter or Poppins
  ExtraBold), white with a dark outline and soft shadow, the spoken word in a highlight colour with a
  10 to 12 percent pop that eases back in about 110 ms.
- **Bold caps**: all caps, thick black stroke, numbers and key words in an accent colour. Punchy, louder.
- **Clean sentence**: one or two lines, sentence case, soft shadow, no stroke. Calm long form.
- **Box**: text on a solid rounded box. Best over busy backgrounds.

Tint key terms in their topic colour (lightened so it reads on the background). Keep the tint system
the same as the graphics.

## Timing and grouping

- Cues follow word times mapped to output time through `timeline.json`. Words inside cut regions are
  dropped.
- Break a cue at punctuation, at a pause of 0.3 s or more, or at the word and character limits
  (`--words-per-cue`, `--max-chars`, about 16 to 20 characters for word pop).
- Minimum on screen about 0.4 s for a cue of word pop; longer sentence cues follow subtitle norms
  (one or two lines, roughly 42 characters per line, no more than about 17 characters per second).
- Never let a cue sit across a layout change at the wrong height; split cues at layout boundaries.

## Placement

- Inside the safe zone: on 1080 x 1920 a typical band is y 1300 to 1500 for full frame, the seam or the
  panel's lower strip during split screen, just above the head when the wall carries headers.
- Never over the face, never over the thing being shown, never over the platform UI.
- Use per window position overrides when the layout changes (`captions.py --windows`).

## Fixes and proofreading

- `fixes.json` maps misheard text to the correct text, single words or phrases:
  `{"lang chain": "LangChain", "argument generation": "augmented generation", "come and git": "comment GIT"}`.
- Always fix product names, people's names and the call to action word.
- Proofread every cue against the subtitle track or the script when one exists. Speech recognition
  expands contractions, drops short words at joins and mishears jargon.
- Keep the creator's voice: do not correct grammar they spoke on purpose.

## Fonts

- Use static font files (a single weight), not variable fonts: the subtitle renderer (libass) can hang or
  silently swap faces on variable fonts.
- Pass the folder with `--fontsdir` to `compose.py` and confirm the face actually rendered by looking at a
  frame. A wrong fallback font is a failed caption.
- Google Fonts static TTFs (Inter, Poppins, Montserrat) are free to use and redistribute.
