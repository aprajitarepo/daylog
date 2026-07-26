#!/usr/bin/env python3
"""Safely add daylog's SessionStart/Stop hooks to ~/.claude/settings.json.

Merges into whatever hooks config already exists rather than overwriting it.
Idempotent: running it twice never adds duplicate entries. Backs up the
previous settings.json before writing.

Usage:
    python3 install_hooks.py           # installs
    python3 install_hooks.py --dry-run # prints the resulting settings.json, changes nothing
    python3 install_hooks.py --uninstall
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

SETTINGS_PATH = Path.home() / ".claude" / "settings.json"
SCRIPT_PATH = Path(__file__).resolve().parent / "claude_session.py"


def _daylog_python() -> str:
    """Resolve the interpreter `dl` itself runs under (guaranteed to have
    PyYAML + the package's other deps installed) rather than emitting a bare
    `python3` hook command. Bare `python3` is not reliable here: which
    `python3` it resolves to depends on PATH order, and the process that
    Claude Code spawns hooks in doesn't always agree with the user's
    interactive shell PATH (e.g. Homebrew's python3 sorts first with no
    PyYAML installed, while the pipx-installed `dl` interpreter always has
    it). Mirrors the same `dl`-shebang trick install.sh already uses for its
    own yaml-writing snippets."""
    dl_path = shutil.which("dl")
    if dl_path:
        try:
            first_line = Path(dl_path).read_text().splitlines()[0]
            if first_line.startswith("#!"):
                return first_line[2:].strip()
        except Exception:
            pass
    print(
        "warning: couldn't resolve dl's interpreter (is `dl` installed? run "
        "install.sh first) -- falling back to this script's own interpreter",
        file=sys.stderr,
    )
    return sys.executable


def _hook_command(python_path: str, event: str) -> str:
    return f"{python_path} {SCRIPT_PATH} {event}"


def _matches_event(command: str, event_arg: str) -> bool:
    """True if `command` is a daylog hook invocation for this event,
    regardless of which python interpreter it was generated with -- so a
    previously-installed hook (e.g. from an older bare-`python3` install)
    is still recognized as "already installed" / removable."""
    return str(SCRIPT_PATH) in command and command.strip().endswith(event_arg)


def _entry_index(hook_list: list, event_arg: str) -> int | None:
    for i, matcher_block in enumerate(hook_list):
        for hook in matcher_block.get("hooks", []):
            if _matches_event(hook.get("command", ""), event_arg):
                return i
    return None


def _write(settings: dict, dry_run: bool) -> None:
    output = json.dumps(settings, indent=2) + "\n"
    if dry_run:
        print(output)
        return
    if SETTINGS_PATH.exists():
        backup = SETTINGS_PATH.with_suffix(".json.bak")
        backup.write_text(SETTINGS_PATH.read_text())
        print(f"backed up existing settings to {backup}")
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(output)


def install(dry_run: bool = False) -> None:
    settings = {}
    if SETTINGS_PATH.exists():
        settings = json.loads(SETTINGS_PATH.read_text())

    hooks = settings.setdefault("hooks", {})
    python_path = _daylog_python()

    for event_name, arg in (
        ("SessionStart", "session-start"),
        ("UserPromptSubmit", "user-prompt-submit"),
        ("Stop", "stop"),
        ("SessionEnd", "session-end"),
    ):
        hook_list = hooks.setdefault(event_name, [])
        idx = _entry_index(hook_list, arg)
        command = _hook_command(python_path, arg)
        if idx is None:
            hook_list.append({"matcher": "", "hooks": [{"type": "command", "command": command}]})
        else:
            # Already installed -- refresh the interpreter path in case `dl`
            # moved (reinstall, pipx upgrade) since the last install.
            hook_list[idx]["hooks"][0]["command"] = command

    _write(settings, dry_run)
    if not dry_run:
        print(f"installed daylog hooks into {SETTINGS_PATH} (using {python_path})")


def uninstall(dry_run: bool = False) -> None:
    if not SETTINGS_PATH.exists():
        print("no settings.json found, nothing to do")
        return
    settings = json.loads(SETTINGS_PATH.read_text())
    hooks = settings.get("hooks", {})

    for event_name, arg in (
        ("SessionStart", "session-start"),
        ("UserPromptSubmit", "user-prompt-submit"),
        ("Stop", "stop"),
        ("SessionEnd", "session-end"),
    ):
        hook_list = hooks.get(event_name, [])
        idx = _entry_index(hook_list, arg)
        if idx is not None:
            hook_list.pop(idx)
        if event_name in hooks and not hooks[event_name]:
            del hooks[event_name]

    _write(settings, dry_run)
    if not dry_run:
        print(f"removed daylog hooks from {SETTINGS_PATH}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--uninstall" in args:
        uninstall(dry_run="--dry-run" in args)
    else:
        install(dry_run="--dry-run" in args)
