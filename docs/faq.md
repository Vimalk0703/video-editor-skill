# FAQ

**Do I need to know how to edit?**
No. You answer a few multiple choice questions. The skill makes the editing decisions and explains them.

**Does it upload my video anywhere?**
No. Everything runs on your machine (or wherever your agent runs). The only downloads are the tools and
models listed in [SECURITY.md](../SECURITY.md). Your agent itself sends text and images to its model
provider as part of normal operation, including contact sheet frames it looks at.

**Which agent works best?**
It is written for Claude Code and Codex and follows the open Agent Skills format. Bigger models make
better creative calls (hooks, graphics, surprise moments). Smaller models follow the scripts fine but may
need more direction on design.

**How long does an edit take?**
A 60 to 90 second reel usually takes 15 to 45 minutes of agent time, mostly transcription and graphic
rendering. Rendering is the slow part on laptops; the skill previews stills before rendering to save time.

**How much does it cost?**
The skill is free. Your agent's usage is billed by your plan with Anthropic or OpenAI. Rich motion
graphics use more tokens than a captions only edit.

**My language is not English.**
Transcription covers 99 languages. Many creators who speak Tamil, Hindi or Spanish choose English graphics
and no captions; the skill asks.

**Can it use my brand?**
Yes. Put your logo, colours and fonts in a folder and mention it, or write them in your style profile.

**Can it add music?**
Yes: your own track, or a licensed one you supply. It ducks the music under your voice and reports the
levels. For famous songs, add them inside Instagram or TikTok instead of baking them in.

**Why does it ask before flipping my video?**
Many creators mirror their footage on purpose. The skill never changes orientation unless you ask.

**The captions use the wrong font.**
Use a static font file (one weight, not a variable font) and pass its folder. See
`skills/video-editor/references/troubleshooting.md`.

**Graphics did not render.**
HyperFrames needs Node 22+ and downloads a headless Chromium on first use. Run `check_env.py`, then
`npx hyperframes --help`. Without Node the skill falls back to simpler graphics and tells you.

**Can I change the skill?**
Yes, it is MIT licensed. See [CONTRIBUTING.md](../CONTRIBUTING.md). Run the evals before and after.

**How do I update?**
`cd video-editor-skill && git pull && ./install.sh`, or ask your agent to update it. Plugin users:
`/plugin marketplace update video-editor-skill`.

**How do I uninstall?**
Delete `~/.claude/skills/video-editor` and/or `~/.agents/skills/video-editor`. Cached models are in
`~/.cache/video-editor`.
