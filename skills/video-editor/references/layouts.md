# Layouts

A layout decides where graphics live and where the speaker lives. Choose per video at intake, and vary
it between beats inside the video. Measure space with `scripts/space.py` before designing anything.

## Contents
- Measuring the frame
- Hybrid (default for talking heads)
- Free space only
- Split screen
- Full screen cutaways and face bubble
- Surface as screen (blank board, wall, monitor)
- Screen recording layouts
- Two speakers
- Rules for every layout

## Measuring the frame

`space.py edit/base.mp4` samples the video, finds the person (segmentation when available, motion
otherwise) and reports:
- `head_box`: the union of head positions with a hair margin. Graphics never enter it.
- `person_box`: where the body usually is.
- `free_zones`: the largest empty rectangles inside the platform safe zone (top band above the head,
  left, right), in output pixels.
Design each graphic for its box. Do not shrink a big design to fit; design a compact one.

## Hybrid (default for talking heads)

- 0 to about 5 s, full frame: kinetic words or chips slam in on key words in the free space above or
  beside the head, punch ins change level 2 or 3 times, first element on frame 0.
- Explanation: split screen. Animated panel in the top half (1080 x 960 on a vertical canvas), speaker in
  the bottom half, cropped so the face sits comfortably (choose the crop from `head_box`). Captions sit on
  the seam or inside the panel's lower strip.
- Payoff and CTA: back to full frame or inside the panel, then an end card over a 2 to 3 s freeze of the
  last frame.
- One continuous panel composition with internal scene changes is better than many abutting panels:
  abutting split overlays flicker between layouts at every boundary.

## Free space only

Graphics live only in measured free zones: headers on the wall above the head, cards to one side. The
speaker is never covered and never cropped. Good for personality led videos and when the face is the
draw. Keep cards compact and big type; free zones on vertical video are small.

## Split screen

Panel on top, speaker below, for the whole explainer. A tab row or progress row in the panel shows the
section (lights up per section, done sections stay half lit). Panel content stays clear of the caption
strip.

## Full screen cutaways and face bubble

3 to 6 s full screen scenes on key lines (a diagram, a 3D object, a UI demo). Between them the face
returns. Variant: keep the speaker alive in a circular face bubble in a top corner inside the safe zone
(never bottom corners, that is where platform UI lives). Transitions: the face shrinks into the bubble,
the scene builds behind it. Full screen graphics also hide unusable footage (a head lifting from notes,
a hard jump).

## Surface as screen (blank board, wall, monitor)

When the shot has a blank whiteboard, wall panel, TV or monitor beside the speaker, it becomes the
display. This consistently reads as a premium edit.

1. **Measure the surface**: read its four inner corners from a full frame with the pixel ruler.
2. **Map it**: compute a homography from a flat design rectangle to those corners (OpenCV
   `getPerspectiveTransform`) and apply it to the graphics layer as a CSS `matrix3d`. Draw the mapped grid
   back onto the still and check it hugs the edges before designing anything.
3. **Find the content zone**: the part of the surface the speaker never stands in (from `space.py`), and
   above the platform's bottom UI. Design vertical stacks for that zone.
4. **Make it read as a screen**: a light wash (around 75 to 80 percent white) with a faint dot grid wiped
   on at frame 0, which also hides glare. Then one scene per beat with a short fade and slide between.
5. **Use the wall above the head** for a header: a tab row per section, a title card per beat, and the
   captions just above the head.
6. **Put the speaker in front**: `matte.py` makes a person matte; `compose.py --matte` lays the speaker
   back over the graphics so hands and markers pass in front of the cards.
7. **Rules**: no zooms (they break the mapping), almost no jump cuts (the locked camera makes them obvious),
   clean infographic cards rather than fake marker strokes, smallest text on the surface about 27 px on a
   1080 wide canvas.

If the surface has real writing on it, it is content, not a screen: keep it fully visible, no zooms while
the speaker points, graphics elsewhere.

## Screen recording layouts

- Full screen recording with the speaker in a face bubble top right.
- Split: recording on top (use contain for screenshots so text is not cropped), face below.
- Zoom regions: punch into the part of the screen being discussed, with a highlight box drawn on.
- Speed up waiting (installs, renders) with a visible "2x" chip; blur anything private.

## Two speakers

Stacked (vertical canvas, one face per half), side by side (landscape), or active speaker full frame with
the listener in a bubble. Label each speaker the first time they talk.

## Rules for every layout

- Platform safe zone: on 1080 x 1920 keep text and key visuals out of roughly the top 220 px, the bottom
  420 px and the right 140 px (the action rail). `qa.py` draws it.
- Graphics never touch `head_box`. Recheck after any crop or zoom change.
- What must stay visible stays visible, the whole time it matters.
- Captions move with the layout (seam during split, below the board writing during full frame).
