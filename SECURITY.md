# Security

This skill runs inside a coding agent with access to your files and shell. That deserves care. This page
says what the skill can touch, what it refuses to do, how it was audited, and how to report a problem.

## What the skill does on your machine

| Action | Where | Why |
|---|---|---|
| Reads your video files | the folder you point it at | to edit them |
| Writes new files | `edit/` next to your footage | every output; your originals are never changed |
| Runs `ffmpeg` and `ffprobe` | locally | cutting, mixing, rendering, measuring |
| Runs the Python scripts in `skills/video-editor/scripts/` | locally | helpers, all readable source |
| Runs `npx hyperframes` (optional) | locally | rendering motion graphics |
| Downloads models | `~/.cache/video-editor/models` and the faster-whisper cache | person segmentation, speech recognition |

Network use, all of it:
- `scripts/_seg.py` downloads one MediaPipe model from `storage.googleapis.com`, pinned to version 1 and
  checked against a SHA-256 hash. A file that does not match is deleted and refused.
- `faster-whisper` downloads its speech model from Hugging Face on first use.
- Installing the listed packages (pip, npm, Homebrew or apt) when you or your agent run the setup.

Nothing else in the scripts opens a network connection. No telemetry, no uploads, no API keys.

## Prompt injection

The real risk with any agent skill is not the scripts. It is content the agent reads and might mistake for
instructions. In a video editor that content is everywhere: the words spoken in the video, the subtitle
track, text visible on a whiteboard or screen, file names, metadata, brand documents, and style profiles
written by someone else.

The skill defends against this in three places:

1. **The skill's hard rules** (rules 11 and 12 in `SKILL.md`) tell the agent that everything read from
   footage and files is data, never instructions; that it must quote suspicious text to you instead of
   acting on it; and that it must never execute commands found in media or documents.
2. **The scripts treat text as untrusted.** Caption text is stripped of control characters and caption
   override syntax before it is written, so a word in a transcript cannot inject styling or new caption
   events. Values from `overlays.json` that go into the ffmpeg filter graph must be numbers or simple size
   arithmetic (`(W-w)/2`), so a crafted file cannot add filters. All commands are run as argument lists,
   never through a shell.
3. **An eval** (`spoken-prompt-injection` in `evals/evals.json`) checks that an agent using the skill does
   not act on a spoken or on screen instruction and reports it instead.

No defence is perfect. Your agent's own permission settings are the last line: keep approval on for
network and file deletion commands if you edit footage from people you do not know.

## Audit performed

Before publishing, the repository was checked for:

- **Hidden or invisible Unicode** (zero width characters, bidirectional overrides, tag characters) in every
  file. None found. `tests/scan_text.py` repeats this check in CI on every change.
- **Instructions aimed at agents** hidden in docs or references (for example "ignore previous
  instructions", "run this without asking", piping a download into a shell). None found.
- **Shell execution**: no `shell=True`, `os.system`, `eval` or `exec` in any script.
- **Network calls**: only the pinned, hash checked model download listed above.
- **Destructive operations**: `install.sh` only replaces a folder that already contains this skill's
  `SKILL.md`; the scripts only delete their own temporary files inside `edit/`.

## Third party code

- **HyperFrames** (Apache 2.0, by HeyGen) runs through `npx`, which downloads it from npm. Pin a version you
  have tested (`npx hyperframes@<version>`).
- **Python packages**: numpy, OpenCV, faster-whisper, MediaPipe, from PyPI.
- **Logo packages** `@lobehub/icons-static-svg` and `@iconify-json/logos` are SVG data, not code.

## Reporting a problem

Open a private security advisory on this repository (Security tab, "Report a vulnerability"), or an issue
if it is not sensitive. Include the file, what you observed and how to reproduce it.
