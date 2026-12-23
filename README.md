# Video Editor skill for Claude Code and Codex

[![ci](https://github.com/Vimalk0703/video-editor-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/Vimalk0703/video-editor-skill/actions/workflows/ci.yml)
![license MIT](https://img.shields.io/badge/license-MIT-blue)
![works with Claude Code and Codex](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex-black)

Turn raw footage into a video you would actually post.

You record. Your coding agent edits. It cuts the pauses, builds motion graphics that explain what you
are saying, adds sound effects that sit under your voice, writes captions, adds an end card, checks its
own work and tells you the measured audio levels. It works for talking heads, whiteboard explainers,
tutorials, screen recordings, interviews, podcasts and vlogs, in any spoken language.

It does not guess what you want. It looks at your footage first, then asks you a few sharp questions with
recommended answers, then edits.

## First talking-head edit

After setup, put a copy of your video in a project folder and try:

> Edit this clip into a reel. Ask me about my style in my language. Clean up restarts and long
> gaps, keep deliberate repeats and natural emphasis. Pick visuals that explain what I say.
> Finish the edit and tell me which cuts I should check.

You can pick a pace, layout, captions and sound. Say which preferences to remember for later.
The agent checks the rough cut before adding effects. The retake helper handles clear restarts
across pauses with precise word timestamps. It leaves uncertain or complete repetitions for
the agent to review. Check names and cuts before posting.

A built-in 3D layer animation runs locally with NumPy and FFmpeg. Other scenes may need
a renderer or assets. [Commands and limitations](docs/scripts.md#retakes-and-3d).
The skill is free. Your agent subscription or model usage can cost extra.

## Set it up

It is one skill. You can install it three ways; pick the first one that fits.

**1. Easiest, for anyone (Claude Code or Codex).** Paste this into your agent:

```
Set up the video editor skill from https://github.com/Vimalk0703/video-editor-skill
```

The agent follows [INSTALL.md](INSTALL.md): it copies the skill into place, checks for ffmpeg, Python and
Node, and asks before installing anything system wide. Restart the agent when it is done.

**2. Claude Code users who want updates.** Install it as a plugin:

```
/plugin marketplace add Vimalk0703/video-editor-skill
/plugin install video-editor@video-editor-skill
```

**3. Manual.**

```bash
git clone https://github.com/Vimalk0703/video-editor-skill.git
cd video-editor-skill
./install.sh --deps        # both agents; --claude or --codex for one
```

Then, for everyone: make a folder, put a video in it, open your agent there and say **"edit this video
into a reel"**. If it is your first time, it starts with six short questions about your channel.

### Skill or plugin?

Same skill either way. The skill is the editor itself (instructions and scripts) and works in Claude Code,
Codex and other agents that read the Agent Skills format. The plugin is only a wrapper that gives Claude
Code users a one command install and updates.

### Getting updates

| Installed with | How updates arrive |
|---|---|
| Plugin | Claude Code picks up new versions when the marketplace refreshes: run `/plugin marketplace update video-editor-skill`, or turn on auto update for it in `/plugin`. |
| Pasting the link, or `install.sh` | No automatic updates. Ask your agent to "update the video editor skill", or `git pull && ./install.sh`. |

Updates never touch your style: your rules live in your own project folder, not in the skill.

## Use it

Put your video in a folder, open your agent in that folder, and say:

```
Edit this video into an engaging reel
```

What happens next:

1. **It looks.** Specs, a contact sheet, a full frame with a pixel ruler, your loudness, and any subtitle
   track already in the file. Transcription starts in the background.
2. **It understands.** The one idea, the beats, the things you name that a graphic could show, and two or
   three places where a surprise would make the idea land.
3. **It asks.** Layout, visual style, hook, sound, plus whatever your footage raises (keep the whiteboard
   visible? captions in which language? real numbers or example values?). Every option is built from your
   footage and the recommended one comes first. Say "autopilot" to skip the questions.
4. **It edits.** Cuts on word boundaries, graphics placed in measured free space, SFX tied to what you see,
   music ducked under your voice, captions with your product names spelled right.
5. **It checks.** Size, loudness, true peak, black or frozen frames, safe zones, the first three seconds.
   Then it walks a quality rubric and fixes what fails.
6. **It delivers.** A full quality file, a copy small enough to send in chat, and a short note: what changed,
   what is illustrative, what you should check, and the measured levels.

## Where it is strong, and where it is not (yet)

Built for people talking to camera: talking heads, whiteboard and screen explainers, tutorials with a
face. It works with caveats for one camera podcasts, non English speech, long videos and multi clip vlogs
(where it defaults to a light touch so it does not over edit). It is not a fit yet for multi camera
switching, footage with little or no speech, edits cut to music, or unattended batches. It does not grade
colour cinematically, stabilise, generate footage or add licensed music, and it cannot listen, so give the
final video one listen. When your video is a weak spot, it tells you before it starts. Full, honest list:
[docs/limitations.md](docs/limitations.md).

## Documentation

| Read this | When |
|---|---|
| [Getting started](docs/getting-started.md) | Your first edit, step by step |
| [Usage examples](docs/usage.md) | Prompts for every kind of video and follow up changes |
| [How it learns your style](docs/personalization.md) | Hard rules and leanings, one video vs always, experiments, undo |
| [Where it is strong and weak](docs/limitations.md) | What it was built for, what works with caveats, what it does not do |
| [How it works](docs/how-it-works.md) | The pipeline and why it is built this way |
| [Scripts reference](docs/scripts.md) | Every helper script, its options and file formats |
| [FAQ](docs/faq.md) | Privacy, cost, languages, fonts, updating, uninstalling |
| [Security](SECURITY.md) | What it touches, prompt injection defences, the audit |
| [Evals](evals/README.md) | How the skill is tested |
| [Contributing](CONTRIBUTING.md) | How to improve it |

## What you need

| Tool | Why | Install |
|---|---|---|
| ffmpeg | every cut, mix and render | `brew install ffmpeg` / `sudo apt install ffmpeg` / `winget install Gyan.FFmpeg` |
| Python 3.10+ with numpy | the helper scripts | usually already there |
| faster-whisper | word level transcripts in 99 languages | `pip install -r requirements.txt` |
| OpenCV and MediaPipe | finding where you are in the frame, putting you in front of graphics | same |
| Node.js 22+ | motion graphics with HyperFrames | nodejs.org or `brew install node` |

Run `python3 skills/video-editor/scripts/check_env.py` any time to see what is missing.

## Never edited a video? Start here

If it is your first video, the skill notices you have no style yet and asks six plain questions: what your
videos are about, who they are for, where you post, your handle, the vibe you want, and captions and sound.
It shows the layout choices drawn on a frame of your own video, so you pick by looking, not by jargon. After
the edit it gives you two or three tips for recording the next one better.

## It learns your style

Every correction teaches it, without turning it into a template:
- Say "never put graphics on my face" once and it becomes a **hard rule**.
- Correct the same thing in two different videos and it becomes a **style leaning**, a default it starts
  from but can step away from.
- Say "just for this one" (or give a full brief) and it follows you exactly, without saving anything.
- Rules can apply to one kind of video, so your whiteboard style and your talking head style stay separate.
- It keeps at most 15 rules, retires leanings you stopped using, and tries one new idea per video so your
  style keeps evolving.

Every rule has an id you can undo ("forget R3"), it all lives in a small readable file in your project,
and nothing from inside a video can ever become a rule. How it works: [docs/personalization.md](docs/personalization.md).

Your profile grows automatically from your corrections. You can also start from [the template](skills/video-editor/assets/style-profile.template.md) or read
[a real profile](examples/style-profile.example.md) from an AI education channel built over dozens of edits.

## What it believes about good editing

These are the rules the skill edits by. Each comes from people who do this for a living.

- **Feeling and meaning come first.** Walter Murch ranks emotion and story above rhythm and continuity.
  The skill keeps laughs, emphasis and pauses that matter, and drops graphics that do not help understanding.
- **The hook is everything in short form.** Something moves on frame one, the promise is said and shown
  together, something changes by second three, the explanation starts by second five.
- **Graphics should explain, not decorate.** Learning research (Mayer's multimedia principles) shows that
  extra material hurts understanding and that highlighting the essential helps. One idea per graphic, one
  new element at a time, landed on the word.
- **Show the real thing.** Real logos, real objects, a UI that looks like the product. Never a number in a box.
- **Motion has weight.** Ease every move, anticipate and follow through, never animate linearly.
- **Your voice wins the mix.** Speech around -14 LUFS, sound effects about 20 dB under, music 13 to 16 dB
  under, true peak below -1 dBTP. Measured, not guessed.
- **Respect the frame.** Nothing covers your face, nothing covers what you said must stay visible, nothing
  important sits under the app's buttons.
- **Never touch what was not asked.** It never flips your footage, never invents claims, and labels any
  example values on screen.

## Safe to run

A video editor reads a lot of untrusted text: what people say on camera, subtitle tracks, writing on a
whiteboard, file names. Any of it could try to give your agent instructions. The skill treats all of it as
data, never as instructions, and tells you when something looks like an injection attempt. Its scripts run
no shell commands, sanitise caption text, validate every value that reaches ffmpeg, and download exactly one
pinned, hash checked model. CI scans every file for hidden Unicode and injected instructions on each change.
Details in [SECURITY.md](SECURITY.md).

## Tested like software

Skills are prompts, so they are tested like prompts. The [evals](evals/README.md) folder follows OpenAI's
guide to testing agent skills and the Agent Skills evaluation guide: trigger tests with negative controls
(it should not fire for "write me a script" or "design a thumbnail"), output tests with assertions on
process, outcome and style, a JSON rubric for a grader agent, and a deterministic checker (`qa.py`) that
fails a render that is the wrong size or too loud.

## What is inside

```
skills/video-editor/
  SKILL.md                 the workflow the agent follows (short, points to references)
  references/              fit and intensity, intake questions, onboarding, learning, craft, layouts, motion
                           graphics, captions, sound, quality bar, delivery, style profile, troubleshooting
  scripts/                 check_env, look, transcribe, pauses, cut, space, matte, make_sfx, mix,
                           captions, compose, qa, deliver, learn, tips, preview_layouts
  assets/                  style profile template
  agents/openai.yaml       Codex display metadata
evals/                     trigger prompts, output evals, rubric schema, how to run them
docs/                      getting started, usage, how it works, scripts, FAQ
tests/                     smoke test, skill validator, hidden text scanner (run in CI)
examples/                  a real style profile
install.sh, INSTALL.md     setup for humans and for agents
.claude-plugin/            Claude Code plugin and marketplace manifests
```

## Credits

- Built from a long run of real edits for [@ai_with_vimal](https://instagram.com/ai_with_vimal).
- Early workflow ideas from [adukhan98/video-edit](https://github.com/adukhan98/video-edit) (MIT).
- Motion graphics render with [HyperFrames](https://github.com/heygen-com/hyperframes) by HeyGen (Apache 2.0).
- Editing principles from Walter Murch, *In the Blink of an Eye*; multimedia learning research by
  Richard E. Mayer; the Disney animation principles by Frank Thomas and Ollie Johnston.
- Skill design from Anthropic's skill authoring best practices, OpenAI's guide to testing agent skills
  with evals, and the open Agent Skills specification.

## License

MIT. Use it, change it, share it. If it helps you post your first video, tell me.
