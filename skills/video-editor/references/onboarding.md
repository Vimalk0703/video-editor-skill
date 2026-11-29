# Onboarding: the first video

Run this once, when no style profile exists. It replaces guessing with six answers that shape every
video after. It takes the creator about two minutes. Skip it when they say "autopilot" or "just edit"
(use defaults and offer onboarding at delivery instead).

## Contents
- Tone for beginners
- The questionnaire
- Turning answers into a profile
- What to explain after the first edit

## Tone for beginners

Someone making their first video may not know what a hook, B-roll or SFX is. Use plain words, give an
example for every choice, and never make them feel behind. "Sound effects (little whooshes and pops when
things appear)" beats "SFX".

## The questionnaire

Ask in one round with the multiple choice tool when the host has one (4 questions per round, so two
rounds), otherwise as a short numbered message. Recommended option first.

**Round 1: who you are**
1. **What are your videos about?** Offer three guesses from the footage's transcript plus "Something
   else". This becomes the topic matched look.
2. **Who are they for?** Complete beginners / people who already know the basics / experts / friends and
   family.
3. **Where will you post?** Instagram Reels / TikTok / YouTube Shorts / long YouTube / several.
4. **Your handle or name for the end card?** Options: "I'll type it" / "No end card yet".

**Round 2: how it should feel**
5. **What vibe?** Calm and clear (clean light, gentle sounds) / Energetic (bold colours, punchy cuts, more
   sound effects) / Premium tech (dark, glowing accents) / Match my brand (I have colours or a logo).
6. **Captions and sound?** Captions on, sound effects only (Recommended for most) / Captions on, effects and
   quiet music / No captions, sound effects only (for speech in one language and graphics in another) /
   Keep it plain, captions only.

Ask the spoken language only if the transcript is ambiguous. Ask about colours only if they chose "Match
my brand".

## Turning answers into a profile

Copy `assets/style-profile.template.md` to `video-style.md` in the creator's project folder (the folder
with their videos), fill in what they answered, and leave the rest blank. Then record the standing
choices as rules so they are applied every time:

```bash
python3 <skill_dir>/scripts/learn.py rule --tier leaning --topic look --text "Calm and clear, clean light look" --source user
python3 <skill_dir>/scripts/learn.py rule --tier leaning --topic captions --text "Captions on, sound effects only" --source user
```

Then continue with the normal intake for this video, using these answers as the recommended options.

## What to explain after the first edit

In the delivery note, add three short lines for a first time creator:
- what the hook is and where theirs is (the first 2 seconds);
- the footage tips from `tips.py` (how to record the next one better);
- that the editor now remembers their style, and that they can say "forget R3" or edit `video-style.md`.
