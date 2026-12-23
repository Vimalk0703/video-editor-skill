# Motion graphics, VFX and surprise moments

## Contents
- The standard: graphics that explain
- Motion rules
- Show the real thing
- Surprise moments catalogue
- Graphic vocabulary
- Look and type
- Building with HyperFrames
- Preview before render
- Checking a render
- Fallbacks

## The standard: graphics that explain

A graphic earns its place when it makes the spoken idea easier to see. Before designing one, write the
single sentence it illustrates. If you cannot, cut it. Viewers forgive a plain shot; they do not forgive
clutter. Signal the essential (highlight the word, the node, the number being discussed) and remove the
rest.

The difference between an edit and a template: a template repeats one card design with different words.
An edit invents a visual for each idea and carries a thread through them.

## Motion rules

From the classic animation principles, the ones that matter most for explainer graphics:
- **Ease every move.** Ease out for entrances (`power3.out`), a small overshoot for pops
  (`back.out(1.4 to 1.7)`), ease in for exits. Linear motion looks robotic.
- **Anticipation and follow through.** A card dips slightly before it flies; a chip overshoots and settles.
- **Staging.** One new element at a time, in the place the eye already is.
- **Timing to speech.** Start each reveal about 0.15 s before its word (from the transcript word times,
  never by eye). Hold the final state at least 1 s. Narration synced cards 3 to 7 s; accents 0.5 to 2 s.
- **Exits matter.** Clear a scene with a fast fade and slide (about 0.3 s) before the next builds.
- **Restraint.** Squash, shake and glitch are spices; use them on the one word that deserves them.

## Show the real thing

When the topic is concrete, the concrete object is the hero, not a number in a box.
- Talking about a product: show its real logo in a tile of its brand colour, a UI that looks like it, a
  screenshot.
- Talking about money: banknotes, a wallet draining, coins stacking.
- Talking about data: a table filling, rows flowing into a pipeline, a messy scan becoming a clean table.
- Talking about AI agents: a chat bubble, a tool call card, a token travelling a graph.
- Talking about an outage: a status console, a blast radius spreading over a grid of services.

Real logos: npm packages `@lobehub/icons-static-svg` (AI companies) and `@iconify-json/logos` (thousands
of tech brands) are reliable sources, or the brand's press kit. Copy the SVG into the graphics project;
never redraw.

A **continuity object** carried across beats (a wallet going from 100 to 0, a progress row lighting up, a
character that reappears) turns separate cards into one story.

## Surprise moments catalogue

Plan two or three per short video, each tied to the meaning of its line.
- **Fake out**: a "ship it" button that turns into an error, a confident answer card that gets stamped
  "hallucinated".
- **The surface powers on**: a blank board or wall lights up with a wipe on the first word.
- **Depth pass**: the speaker's hand moves in front of the graphic (person matte).
- **Zoom out to scale**: on "millions", pull back to an endless grid of the thing.
- **Freeze frame and label**: freeze on a face reaction, add a tag, release.
- **Physical objects**: 3D tilt, shadows, motion blur on fast moves, things that fall, stack, shatter.
- **Counter or timer**: a ring timer from the hook ("60 seconds"), a counter racing to a number.
- **Before and after wipe**: slide a divider across a bad and good version.
- **Sound drop**: everything goes silent for half a second before the key line.
- **Cursor or hand reveal**: an on screen cursor clicks the thing the speaker names.
- **Glitch or shake** on words like "broken", "fails", "crash" (sparingly).

## Graphic vocabulary

| Graphic | Where | Use |
|---|---|---|
| Kinetic words / chips | free space, hook | land on key spoken words in the first seconds |
| Title card per beat | wall or panel header | names the section being explained |
| Tab or progress row | header | shows where we are in a list of sections |
| Explainer panel | split top half | lists, comparisons, diagrams, UI demos |
| Lower third | lower area inside safe zone | name and role the first time someone speaks |
| Callout | near the subject | a number or phrase the speaker stresses |
| Full screen scene | full | big moments, 3D objects, covering a bad shot |
| Face bubble | top corner | keeps the speaker present during a full screen scene |
| End card | full, over a freeze | the takeaway, the handle, the ask |

## Look and type

- Use the style profile's colours and fonts. No profile: one sturdy sans (Inter, Poppins, Montserrat) at
  700 to 900 weight, a mono (JetBrains Mono) for code and data, and a palette of 5 to 7 bright colours
  where each topic owns one colour everywhere (tab, card accent, arrow, caption tint).
- Cards: white or near white, 24 to 30 px radius, soft shadow, generous padding. Dark tech: navy or black
  glass panels with one neon accent.
- Text sizes on a 1080 wide vertical canvas: titles 48 to 80 px, labels 30 to 40 px, nothing under 26 px.
- Contrast: text must read on a phone at arm's length. Check a frame at 50 percent size.

## Building with HyperFrames

HyperFrames (open source, Apache 2.0, by HeyGen) renders HTML, CSS and GSAP into frame accurate video,
including transparent video. Install its own agent skills for the full syntax:
`npx skills add heygen-com/hyperframes`. The patterns that matter here:

- One composition per graphic (or one long composition for a continuous panel), canvas exactly the
  output size, transparent background. Root element carries `data-composition-id`, `data-width`,
  `data-height`; timed elements carry `data-start` and `data-duration`; a paused GSAP timeline is
  registered on `window.__timelines[<id>]`.
- Pin the version you tested (`npx hyperframes@<version> ...`) so a new npm release cannot change what
  runs on the user's machine. Logo packages are data (SVG files), but install them from npm by exact name.
- Commands: `npx hyperframes init <dir>`, `npx hyperframes preview`, `npx hyperframes snapshot` (stills),
  `npx hyperframes render` (check `--help` for the transparent format flag; `--format mov` gives ProRes
  4444 with alpha). Rendering is slow on small machines: run it in the background and poll a log file.
- Put the spoken word times into the composition as data (a `words` array) and drive reveals from them.
- Vendor everything locally: copy `gsap.min.js`, fonts (as local `@font-face` files) and logo SVGs into the
  project. No CDN at render time.
- Gotchas: frames are rendered by seeking, so `tl.call` and `onUpdate` callbacks do not fire; swap text by
  stacking elements and toggling opacity with `tl.set`. `fromTo` hides elements at time 0, `to` does not.
  SVG arrowheads (`marker-end`) show before the line draws; hide them until the draw finishes. Wait for
  fonts and images to load before the first frame. First and last frames should be fully transparent
  unless the graphic is meant to hold.

Other engines work too (Remotion, Motion Canvas, After Effects via the user, plain ffmpeg drawtext for
simple text). What matters is transparent output at the exact canvas and fps.

## Preview before render

Rendering is the slow step. Take stills of the composition at 6 to 12 key times, composite each over the
real base frame at that time (and the matte on top if used), and look at them. Fix layout from stills,
then render once.

## Checking a render

- Same width, height and fps as the base; an alpha channel; duration matches its window.
- Composite over the base and look at frames at its start, its busiest moment and its end.
- Nothing inside `head_box`, nothing important in the platform UI bands, captions not covered.
- Set the overlay's duration in `overlays.json` to the render's real duration (`ffprobe`).

## Fallbacks

No Node or no Chromium: render simple graphics as PNG sequences with Python (Pillow) and overlay them,
or use ffmpeg `drawtext` with fades for kinetic words. Say in the delivery note that richer graphics need
HyperFrames.

## 3D in the edited shot

Use a 3D reveal for spatial relationships. For a three-stage stack, place the separated
midpoint on the spoken comparison. The helper renders three opaque slabs with an
orthographic camera, face shading and depth occlusion against transparent pixels.
The square must remain empty for the full beat. Use a cutaway if it cannot fit.
Example overlay entry for a two-second output beat starting at 3.5 seconds:

```json
[{"file":"edit/layers.mov","start":3.5,"duration":2}]
```

For a custom 3D shot, match the camera perspective, scale, lighting direction and shadows
to the plate. Render with straight alpha. For a moving camera, verify tracking through
the whole shot or choose a screen-space graphic. Do not claim tracking, simulation or a
custom model if only the built-in layers were rendered. Use matte occlusion only after
checking hair, hands and fast motion. A clean 2D diagram is a useful fallback if agreed.
