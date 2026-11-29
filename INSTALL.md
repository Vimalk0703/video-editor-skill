# Setup instructions for AI coding agents

If you are Claude Code, Codex or another coding agent and a user gave you this repository link and asked
you to set it up, follow these steps in order. Tell the user what you are doing in one line per step.

## 1. Get the repository

```bash
git clone --depth 1 https://github.com/Vimalk0703/video-editor-skill.git ~/video-editor-skill
cd ~/video-editor-skill
```

If it is already cloned, `git pull` instead.

## 2. Install the skill

Ask the user only if it is unclear which agent they use. Otherwise:

- You are **Claude Code**: `./install.sh --claude` (copies to `~/.claude/skills/video-editor`).
- You are **Codex**: `./install.sh --codex` (copies to `~/.agents/skills/video-editor`).
- Both, or unsure: `./install.sh`.
- The user wants it for one project only: `./install.sh --project <project folder>`.

On Windows without bash, copy the folder `skills/video-editor` to `%USERPROFILE%\.claude\skills\video-editor`
and/or `%USERPROFILE%\.agents\skills\video-editor`.

Claude Code users can instead install it as a plugin:
`/plugin marketplace add Vimalk0703/video-editor-skill` then `/plugin install video-editor@video-editor-skill`.
Do not use both the plugin and the copied folder; pick one.

## 3. Install the tools

Run the checker and install whatever it reports as missing:

```bash
python3 ~/video-editor-skill/skills/video-editor/scripts/check_env.py
```

- **ffmpeg** (required): macOS `brew install ffmpeg`, Ubuntu `sudo apt-get install -y ffmpeg`,
  Windows `winget install Gyan.FFmpeg`.
- **Python packages**: `python3 -m pip install -r ~/video-editor-skill/requirements.txt`
  (add `--break-system-packages` or use a virtual environment if pip refuses).
- **Node.js 22+** (for motion graphics with HyperFrames): macOS `brew install node`, others from nodejs.org.
- Optional, recommended: the HyperFrames agent skills for graphics syntax, `npx skills add heygen-com/hyperframes`.

Ask the user before installing system packages with sudo or Homebrew. Python packages and the speech
model (downloaded on first transcription, about 1.5 GB for `medium`) are fine to install, but mention the
download size.

## 4. Confirm

Run the checker again. When it says `ready`, tell the user:

1. Restart Claude Code or Codex so the skill loads.
2. Put a video in a folder, open the agent there, and say something like
   "edit this video into an engaging reel".
3. The skill will look at the footage, ask a few questions, then edit.
4. Optional: copy `skills/video-editor/assets/style-profile.template.md` to `video-style.md` in their
   video folder and fill in their handle, colours and preferences. The skill also offers to create it
   after the first edit.
