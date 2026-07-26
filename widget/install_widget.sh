#!/usr/bin/env bash
# Renders daylog.widget/index.jsx.template (substituting the resolved `dl`
# path) and writes it into Übersicht's widgets folder. Übersicht hot-reloads
# on file change, so it should appear on your desktop within a few seconds
# of running this (with Übersicht open).
#
# Safe to re-run any time (e.g. after `dl` moves) — it just overwrites the
# rendered copy.

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

WIDGETS_DIR="$HOME/Library/Application Support/Übersicht/widgets"
DEST="$WIDGETS_DIR/daylog.widget"

if [ ! -d "/Applications/Übersicht.app" ] && [ ! -d "$HOME/Applications/Übersicht.app" ]; then
  echo "Übersicht.app not found in /Applications or ~/Applications."
  echo "Install it first: brew install --cask ubersicht"
  echo "(no admin rights? use: brew install --cask ubersicht --appdir=~/Applications)"
  exit 1
fi

DL_PATH="$(command -v dl || true)"
if [ -z "$DL_PATH" ]; then
  echo "\`dl\` not found on PATH — run ./install.sh from the daylog repo root first."
  exit 1
fi

# Übersicht launches widgets with its own bare-bones PATH (no ~/.local/bin,
# no Homebrew, nothing from .zshrc), so the "Standup" button's `dl standup
# --ai` can't find `claude` at click time even though it's right here at
# install time. Bake this shell's resolved directory in so the widget can
# prefix it onto PATH itself (same fix as CLAUDE_PATH_DIR in
# reminders/install_reminders.py). Falls back to a placeholder if `claude`
# isn't installed — Standup then just degrades to the non-AI template, same
# as it does everywhere else `claude` is missing.
CLAUDE_PATH="$(command -v claude || true)"
if [ -z "$CLAUDE_PATH" ]; then
  echo "warning: \`claude\` not found on PATH — the Standup button's AI polish will"
  echo "silently skip until you install \`claude\` and re-run this installer."
  CLAUDE_PATH_DIR="/usr/local/bin"
else
  CLAUDE_PATH_DIR="$(dirname "$CLAUDE_PATH")"
fi

mkdir -p "$DEST"
sed -e "s#{{DL_PATH}}#$DL_PATH#g" -e "s#{{CLAUDE_PATH_DIR}}#$CLAUDE_PATH_DIR#g" daylog.widget/index.jsx.template > "$DEST/index.jsx"

echo "wrote $DEST/index.jsx (using dl at $DL_PATH)"
echo
echo "If Übersicht isn't running yet, open it once (⌘Space, type Übersicht)."
echo "It grants Accessibility permission on first launch and shows the widget"
echo "on your desktop within a few seconds — no restart needed after that."
echo
echo "To reposition/restyle: edit the 'left'/'top' values in the className"
echo "at $DEST/index.jsx (Übersicht hot-reloads on save)."
