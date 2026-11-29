# Editing craft

What the best editors agree on, turned into rules you can apply from a transcript and a few frames.

## Contents
- Priorities: what to protect when things conflict
- Story structures
- The hook
- Pacing and attention
- Cutting a talking head
- Cut points and padding
- Fillers and slips
- When not to cut
- Long form

## Priorities

Walter Murch (In the Blink of an Eye) ranks what a cut must respect: emotion first, then story, then
rhythm, then eye trace, then the 2D plane of the screen, then 3D space. When you must sacrifice, give up
from the bottom. For creator video this becomes:

1. **Feeling**: does this moment land? A laugh, a pause before a reveal, real emphasis. Keep it.
2. **Meaning**: does the viewer understand the point right now? Graphics that confuse lose to no graphic.
3. **Rhythm**: does the pace match the energy? Tight for punchy, breathing room for weight.
4. **Where the eye is**: put the new thing where the eye already is (near the face, near the last graphic).
   Never make the eye jump across the frame and back within a second.
5. **Continuity**: jump cuts are accepted in creator video; a head jerk or a hand teleporting is not.

## Story structures

Pick one per video, adapt freely.
- Creator explainer: HOOK, THESIS, 2 to 4 POINTS, PAYOFF, CTA.
- Myth buster: CLAIM, WHY PEOPLE BELIEVE IT, THE EVIDENCE, THE TRUTH, WHAT TO DO.
- Comparison: HOOK (A vs B), WHAT EACH IS, WHEN TO USE WHICH, VERDICT.
- Tutorial: RESULT FIRST, SETUP, STEPS, GOTCHAS, RECAP.
- Story: SITUATION, COMPLICATION, TURN, LESSON.
- Ad: HOOK, PROBLEM, PRODUCT, PROOF, OFFER, CTA.

## The hook

The first one to three seconds decide whether anyone sees the rest. Short form feeds give the viewer a
reason to stay or they scroll.

- **Frame one already moves.** First graphic lands on frame 0, the cut starts on the first spoken word, no
  logo intro, no "hey guys".
- **Say and show the promise together.** The key words appear on screen as they are spoken (many people
  watch muted).
- **Open the loop.** A question, a bold claim, a result shown before it is explained, a "stay for the last
  one" tease, a timer.
- **Something changes by second 3**: a punch in, a layout switch, a second element.
- **Move into the explanation by about second 5.** Do not let the hook outstay its welcome.
- **A/B hooks**: when the strongest line is not the first line, offer version B that opens on it, then
  rolls back to the start. Retime every graphic through the timeline when reordering.

## Pacing and attention

Change is what holds attention, but change must carry meaning. Research on learning from video (Mayer's
multimedia principles) is blunt: extraneous material hurts understanding; signals that highlight the
essential help; graphics plus narration beat graphics plus narration plus the same words as text.

- Short form: some visual change every 2 to 5 seconds (a cut, a punch in, a graphic step, a layout
  switch). Not every change needs new B-roll.
- A pattern interrupt every 10 to 20 seconds in short form, every 30 to 90 seconds in long form: a layout
  change, a surprise moment, a sound drop, a freeze frame.
- Graphics on message carrying beats only. A personal story setup can stay on the face; a list of three
  things deserves a panel.
- Never two new things at once. One element appears, the eye lands, then the next.
- Vary the layout between neighbouring beats so no two look the same.

## Cutting a talking head

- Speech is the spine. Cut candidates come from word boundaries and silence, then check the picture.
- Short form: remove internal pauses at or above the threshold (0.25 to 0.35 s for punchy, 0.4 s for
  explainers). Alternate punch in levels across jump cuts (1.0, 1.08, 1.15) so cuts feel deliberate, and
  anchor zooms so the head does not rise into wall graphics.
- Never zoom while the speaker points at something that must stay visible.
- Watch the head: speakers who read notes look down right after a line and lift their head before the
  next. End tight after the last word and start on the first word, or cover the move with a full screen
  graphic.
- Keep laughs, smiles and emphasis beats intact. Extend past a punchline; the reaction is the beat.

## Cut points and padding

- Silences of 400 ms or more are the cleanest cut points; 150 to 400 ms are usable with a check; under
  150 ms is mid phrase.
- Pad 40 to 80 ms before the first kept word and 60 to 100 ms after the last.
- Snap every cut to a frame boundary and trim audio to exactly the frame count, or sync drifts over many
  cuts. `cut.py` does this.
- Fade audio 20 to 30 ms at every join or every cut clicks.
- Speaker handoffs want 300 to 600 ms of air.

## Fillers and slips

- Cut: false starts, repeated sentences (keep the better take, usually the last), "um", "uh", throat
  clears, sentence opening "so" or "basically" when they add nothing, trailing restatements.
- Fillers glued to the next word have no silence; find the dip in the energy envelope and check the joined
  audio reads as the intended words (transcribe the joined clip if unsure).
- Drop any cut that loses a real word. A slightly loose line beats a clipped word.

## When not to cut

- A locked camera where a surface is used as the screen: jump cuts break the illusion. Cut only pauses
  that save real time.
- A delivery that is already tight: trim the start and end, fix slips, leave the rest.
- Emotional or comedic timing: pauses are part of the joke.

## Long form

- Hook in the first 15 to 30 seconds, then deliver on the promise quickly.
- Re-hook every few minutes: "but here is where it gets weird", a new chapter card, a change of setting.
- Calm pacing with periodic bursts beats constant frenzy for 10+ minute videos.
- Chapters with titles; B-roll over explanations longer than two sentences.
