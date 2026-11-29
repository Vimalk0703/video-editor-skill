# Getting started: your first edit in 15 minutes

This walks you from nothing to a finished reel. No editing experience needed.

## 1. Install your coding agent

You need one of these:
- **Claude Code**: https://claude.com/claude-code (terminal, desktop app or IDE extension)
- **Codex**: https://developers.openai.com/codex

Any agent that supports the open Agent Skills format (a folder with a `SKILL.md`) can use this skill.

## 2. Install the skill

Open your agent anywhere and paste:

```
Set up the video editor skill from https://github.com/Vimalk0703/video-editor-skill
```

The agent clones the repo, copies the skill into place, checks for ffmpeg, Python packages and Node, and
asks before installing anything with Homebrew or sudo. When it says you are ready, **restart the agent**.

Manual install, if you prefer:

```bash
git clone https://github.com/Vimalk0703/video-editor-skill.git
cd video-editor-skill
./install.sh --deps
```

## 3. Prepare a folder

```
my-reel/
  raw_take.mp4        <- your video, straight from the phone
  video-style.md      <- optional: your style profile (see below)
```

Tips for footage that edits well:
- Leave a little empty space above your head or to one side. Graphics live there.
- If you stand next to a whiteboard, wall or TV, keep it blank if you want graphics on it, or write on it
  if you want it to be the content.
- Clip a mic on. Clean audio matters more than a sharp picture.
- Start talking straight away. The skill trims the start, but the energy of the first line is yours.

## 4. Ask for the edit

Open your agent in that folder and say:

```
Edit raw_take.mp4 into an engaging Instagram reel
```

The agent takes a quick look (about two minutes), then asks you a few questions. Typical first round:

> **Layout**: The wall above your head is empty, so:
> 1. Hybrid: kinetic words on the wall for the hook, then a split screen panel (Recommended)
> 2. Graphics on the wall only, you are never covered
> 3. Full screen cutaways on key lines, your face in a corner bubble
>
> **Visual style**: 1. Topic matched UI (a code editor, since you talk about Python) (Recommended)
> 2. Dark tech 3. Clean light
>
> **Hook**: 1. One version (Recommended) 2. A/B pair, version B opens on "Most people get this wrong"
>
> **Sound**: 1. SFX only (Recommended) 2. SFX plus a quiet music bed

Answer with numbers, or in your own words. Say **autopilot** to skip questions and take the
recommendations.

## 5. Review and iterate

You get:
- `edit/final.mp4`, the full quality master
- `edit/final_chat.mp4`, a copy under 30 MB
- a short note: what changed, what is illustrative, what to check, the measured audio levels

Ask for changes in plain words:

```
Make the hook punchier and move the second graphic one second earlier
The sound effects are too loud
Spell it "LlamaIndex", not "Llama index"
Give me a 16:9 version for YouTube
```

Small changes are fast because everything is kept in `edit/`.

## 6. It remembers

Your first video starts with six short questions about your channel and the vibe you want; the answers
become `video-style.md`. Every correction after that is written down automatically, and anything you
correct twice becomes a rule. You will get two or three tips for recording your next video, too.
See [how it learns your style](personalization.md).

Next: [usage examples](usage.md) for every kind of video.
