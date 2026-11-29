#!/usr/bin/env bash
# Install the video-editor skill for Claude Code and/or Codex, then check dependencies.
#
#   ./install.sh                 install for both Claude Code and Codex (user level)
#   ./install.sh --claude        Claude Code only   (~/.claude/skills/video-editor)
#   ./install.sh --codex         Codex only         (~/.agents/skills/video-editor)
#   ./install.sh --project DIR   install into a project instead (DIR/.claude/skills and DIR/.agents/skills)
#   ./install.sh --deps          also pip install the Python packages
#
# Safe to run again: it replaces only the video-editor skill folder it installed.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$HERE/skills/video-editor"
CLAUDE=1; CODEX=1; DEPS=0; BASE="$HOME"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude) CODEX=0 ;;
    --codex) CLAUDE=0 ;;
    --project) BASE="$(cd "$2" && pwd)"; shift ;;
    --deps) DEPS=1 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "unknown option $1"; exit 1 ;;
  esac
  shift
done

copy_to () {
  local dest="$1/video-editor"
  mkdir -p "$1"
  if [[ -e "$dest" && ! -f "$dest/SKILL.md" ]]; then
    echo "refusing to replace $dest: it exists and is not a skill folder"; exit 1
  fi
  rm -rf "$dest"
  cp -R "$SRC" "$dest"
  echo "installed: $dest"
}

[[ $CLAUDE == 1 ]] && copy_to "$BASE/.claude/skills"
[[ $CODEX == 1 ]] && copy_to "$BASE/.agents/skills"

if [[ $DEPS == 1 ]]; then
  PIP_FLAGS=""
  python3 -m pip install --help 2>/dev/null | grep -q break-system-packages && PIP_FLAGS="--break-system-packages"
  python3 -m pip install --user $PIP_FLAGS -r "$HERE/requirements.txt" || \
    python3 -m pip install $PIP_FLAGS -r "$HERE/requirements.txt"
fi

echo
python3 "$SRC/scripts/check_env.py" || true
echo
echo "Done. Restart Claude Code or Codex so it picks up the skill."
echo "Then drop a video in a folder and say: edit this video into a reel"
