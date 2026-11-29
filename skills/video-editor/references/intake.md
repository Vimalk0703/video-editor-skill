# Intake question bank

The intake is where a good edit is won. The creator knows things you cannot measure: who the video is
for, what must stay visible, what "good" means to them. Ask once, well, and then work.

## Contents
- How to ask
- The four core questions
- Questions the footage raises
- Questions by video type
- Second round (only if needed)
- Recording the answers

## How to ask

- Look first. Build every option from the footage: "The wall above your head is empty, so headers can live
  there" is a real option; "Layout B" is not.
- Use the host's multiple choice tool if it has one: at most 4 questions per round, 2 to 4 options each,
  recommended option first with "(Recommended)", a one line description of what each option produces.
- When a style profile exists, offer "Same as last video" first and describe what that means.
- One round is the goal. A second round only for things the transcript raised that change the edit.
- Never ask what you can measure: fps, orientation, face position, where pauses are, which words are fillers.
- If the user says "autopilot", "just do it", "you decide": pick the recommended options, say which ones you
  picked at the top of the delivery note, and go.

## Beginner mode

For a first time creator, the same questions in plain words, each with a one line example of the result:
- Layout: "Words pop up in the empty space above your head, then a panel explains the steps while you talk
  below it" instead of "Hybrid".
- Sound: "Little whoosh and pop sounds when things appear (no music)" instead of "SFX only".
- Hook: "The first two seconds decide if people keep watching. Start with your boldest line?"
Show `edit/look/layouts.jpg` from `preview_layouts.py` so they choose by looking at their own frame.

## The four core questions (always)

**1. Layout and intensity.** Pick 2 to 4 that fit this footage (catalogue in `layouts.md`, intensity in
`fit.md`).
- Light touch: clean cuts, clear audio, captions if wanted, a title and an end card, almost no graphics.
  Recommend it for vlogs, personal stories and casual updates.
- Hybrid: hook full frame with kinetic words, then a split screen panel for the explanation, full frame
  again for the payoff. Safe default for talking heads.
- Free space only: graphics live in the empty wall or side, the speaker is never covered. Best when the
  speaker's face carries the video.
- Split screen throughout: animated panel on top, speaker below. Best for dense explainers.
- Full screen cutaways: 3 to 6 s scenes on key lines, face returns between them, optionally a face bubble.
- Surface as screen: a blank whiteboard, wall, TV or monitor in shot becomes the display, graphics mapped
  onto it in perspective, speaker matted in front. Offer first when there is a blank surface.

**2. Visual style.**
- The creator's series look (from the style profile).
- Topic matched UI: the graphics look like the thing discussed (code editor for code, SQL editor for SQL,
  chat app for messaging, dashboard for data, terminal for CLI, browser for websites, an incident console
  for outages).
- Dark tech: deep navy or black, neon accents, glass panels.
- Clean light: off white panels, soft shadows, one accent colour.
- Brand kit: from files they supply (logo, colours, fonts).

**3. Hook.**
- One version, the opening made to move from frame one.
- A/B pair: version B reorders the opening to start on the strongest problem line or result. Name the line
  you would use.

**4. Sound.**
- SFX only, synthesized, tied to visible events.
- SFX plus a quiet music bed, ducked under the voice (their track, or a licensed one; offer two moods).
- No added sound.

## Questions the footage raises

Ask the ones that apply:
- **What must stay visible?** Whiteboard writing, a product, a screen, hands doing something. Then no zooms
  while they point at it, and no graphics over it.
- **Spellings**: product names, people, places, jargon the transcript may mishear. Offer your best guess.
- **Captions**: on (style) or off. Many creators who speak a language other than English want English
  graphics and no captions. Ask which language on screen text should be in.
- **Real or example details**: should screens show their real numbers, accounts and names, or labelled
  example values?
- **Length**: keep the full take, tighten pauses only, or cut to a target (for example under 60 s).
- **Call to action**: the ask ("comment GUIDE", "follow for part 2"), the handle, the end card.
- **Delivery**: chat copy size limit, the folder to save into, extra formats (16:9, 1:1, 4:5).
- **Review**: show a beat sheet first, or go straight to the edit.
- **Orientation**: only if it looks mirrored AND text in shot reads backwards. Ask; never flip by default.

## Questions by video type

**Talking head (any language)**: layout, hook, zoom style (punch ins on cuts, none, only on emphasis),
caption style or none, how tight (natural, tight, very tight).

**Whiteboard or presenter at a surface**: is the writing content (keep fully visible, no zooms while
pointing) or is the board blank (use it as a screen)? Where do headers go (wall above the head)?

**Tutorial or screen recording**: zoom on cursor regions, highlight boxes, blur anything private, speed up
waiting time, chapter cards, keyboard shortcut callouts.

**Interview or podcast (2+ people)**: who is the main voice, speaker labels, which moment is the clip,
reaction shots, layout for two faces (stacked, side by side, active speaker).

**Product demo or ad**: brand kit, the one benefit, proof moments, offer and CTA, legal lines, aspect ratios
needed.

**Vlog or story**: the emotional arc, music mood, keep ambient sound or not, title cards for places or days.

**Long form YouTube**: chapters, re-hooks every few minutes, B-roll needs, thumbnail moment to flag.

## Second round (only if needed)

After the transcript, if something changes the edit: a claim you cannot verify, a section that could be
cut, a number that might be wrong, two candidate hook lines, a caption style choice (render 3 styles on a
real frame as one grid image and let them pick; caption look is a taste call, show it, do not describe it).

## Recording the answers

Write the answers at the top of `edit/plan.md`. At delivery, offer to save the durable ones (look, layout
that worked, sound levels, fixes list, handle, folder) to the style profile.
