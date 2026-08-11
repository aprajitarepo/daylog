"""`dl doctor` — report what each integration can actually reach.

Every capture path in daylog fails soft: `gh` returns [] when unauthenticated,
the Jira checkpoint reports zero when a site isn't granted, the Stop hook
simply never fires if it was never installed. That is the right behaviour for
a background tool -- nothing should block the 17:45 checkpoint -- but it means
a broken integration and an genuinely quiet day look identical.

This turns those silent gaps into lines you can read. It never raises and
never writes anything.
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from daylog.config import CONFIG_PATH, DATA_DIR, DAYLOG_HOME

OK = "ok"
WARN = "warn"
FAIL = "fail"
SKIP = "skip"


@dataclass
class Check:
    name: str
    status: str
    detail: str
    fix: Optional[str] = None


def _run(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    """Best-effort subprocess: returns (returncode, combined output)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()
    except (subprocess.TimeoutExpired, OSError) as exc:
        return 1, repr(exc)


def check_store() -> Check:
    if not DAYLOG_HOME.exists():
        return Check("store", FAIL, f"{DAYLOG_HOME} does not exist", "run any `dl` command once")
    days = len(list(DATA_DIR.glob("*.jsonl"))) if DATA_DIR.exists() else 0
    cfg = "config.yaml present" if CONFIG_PATH.exists() else "config.yaml missing (defaults in use)"
    return Check("store", OK, f"{DAYLOG_HOME}, {days} day file(s), {cfg}")


def check_github() -> Check:
    """`gh` unauthenticated is the single most common silent gap: fetch_*_prs
    returns [] rather than raising, so sync contributes nothing, forever."""
    if not shutil.which("gh"):
        return Check("github", FAIL, "gh not installed — PR capture is off",
                     "brew install gh && gh auth login")
    code, out = _run(["gh", "auth", "status"])
    if code != 0:
        return Check("github", FAIL, "gh installed but not authenticated",
                     "gh auth login   (needs 'repo' and 'read:org')")

    hosts = [ln.strip() for ln in out.splitlines()
             if ln and not ln.startswith(" ") and not ln.startswith("✓")]
    scopes_line = next((ln.strip() for ln in out.splitlines() if "Token scopes" in ln), "")
    missing = [s for s in ("repo", "read:org") if s not in scopes_line]
    detail = f"authenticated to {', '.join(hosts) or 'github.com'}"
    if missing:
        return Check("github", WARN, f"{detail}; missing scope(s): {', '.join(missing)}",
                     f"gh auth refresh -s {','.join(missing)}")
    if len(hosts) > 1:
        detail += " — note: sync queries the default host only"
    return Check("github", OK, detail)


def check_claude() -> Check:
    if not shutil.which("claude"):
        return Check("claude", WARN,
                     "claude not on PATH — AI standups fall back to the template, "
                     "and the Jira/Confluence/Outlook checkpoints do nothing",
                     "install Claude Code, or use scripts/jira-sync.sh for Jira")
    return Check("claude", OK, "on PATH")


def check_hook() -> Check:
    settings = Path.home() / ".claude" / "settings.json"
    if not settings.exists():
        return Check("claude-code hook", WARN, "~/.claude/settings.json not found",
                     "python3 hooks/install_hooks.py")
    try:
        hooks = json.loads(settings.read_text()).get("hooks", {})
    except (json.JSONDecodeError, OSError) as exc:
        return Check("claude-code hook", WARN, f"could not read settings.json: {exc!r}")
    installed = [ev for ev in ("SessionStart", "Stop")
                 if "daylog" in json.dumps(hooks.get(ev, []))]
    if not installed:
        return Check("claude-code hook", WARN, "not installed — coding sessions aren't captured",
                     "python3 hooks/install_hooks.py")
    return Check("claude-code hook", OK, f"{' + '.join(installed)} registered")


def check_jira_script() -> Check:
    """The deterministic Jira path. Absent is fine — it's opt-in."""
    conf = DAYLOG_HOME / "jira.conf"
    if not conf.exists():
        return Check("jira (script)", SKIP, "not configured — MCP path in use",
                     "./scripts/jira-sync.sh setup   (deterministic, no --dangerously-skip-permissions)")
    sites, email = [], None
    for line in conf.read_text().splitlines():
        if line.startswith("JIRA_SITES="):
            sites = [s for s in line.split("=", 1)[1].strip().strip('"').split() if s]
        elif line.startswith("JIRA_SITE="):
            sites = [line.split("=", 1)[1].strip().strip('"')]
        elif line.startswith("JIRA_EMAIL="):
            email = line.split("=", 1)[1].strip()
    if not sites or not email:
        return Check("jira (script)", WARN, f"{conf} incomplete", "./scripts/jira-sync.sh setup")
    if shutil.which("security"):
        code, _ = _run(["security", "find-generic-password", "-s", "daylog-jira", "-a", email, "-w"])
        if code != 0:
            return Check("jira (script)", WARN, f"{len(sites)} site(s) configured, no token in Keychain",
                         "./scripts/jira-sync.sh setup")
    return Check("jira (script)", OK, f"{len(sites)} site(s): {', '.join(sites)}")


def check_calendar(cfg: dict) -> Check:
    backend = cfg.get("calendar_sync", {}).get("backend", "eventkit")
    if not cfg.get("calendar_sync", {}).get("enabled", True):
        return Check("calendar", SKIP, "disabled in config.yaml")
    if backend == "outlook":
        return Check("calendar", SKIP,
                     "outlook backend — runs through headless claude + Microsoft 365 MCP; "
                     "reachability can't be checked from here")
    if platform.system() != "Darwin":
        return Check("calendar", FAIL, "eventkit backend is macOS-only",
                     'set calendar_sync.backend: "outlook"')
    if not shutil.which("osascript"):
        return Check("calendar", FAIL, "osascript missing")
    return Check("calendar", OK, "eventkit backend via osascript "
                                 "(macOS may still prompt for Calendar access on first sync)")


def check_launchd(cfg: dict) -> Check:
    if platform.system() != "Darwin":
        return Check("schedules", SKIP, "launchd is macOS-only — use cron (see reminders/daylog-cron.md)")
    code, out = _run(["launchctl", "list"])
    if code != 0:
        return Check("schedules", WARN, "could not query launchctl")
    wanted = {
        "com.daylog.remind": "evening gap-fill nudge",
        "com.daylog.calsync": "calendar sweep + checkpoint",
        "com.daylog.morningbrief": "morning brief",
    }
    if not cfg.get("morning_brief", {}).get("enabled", False):
        wanted.pop("com.daylog.morningbrief")
    loaded = [label for label in wanted if label in out]
    missing = [f"{label} ({desc})" for label, desc in wanted.items() if label not in out]
    if missing:
        return Check("schedules", WARN, f"{len(loaded)}/{len(wanted)} loaded; missing: {', '.join(missing)}",
                     "python3 reminders/install_reminders.py")
    return Check("schedules", OK, f"{len(loaded)} job(s) loaded")


def check_widget() -> Check:
    if platform.system() != "Darwin":
        return Check("widget", SKIP, "Übersicht widget is macOS-only")
    path = Path.home() / "Library" / "Application Support" / "Übersicht" / "widgets" / "daylog.widget"
    if not path.exists():
        return Check("widget", SKIP, "not installed", "./widget/install_widget.sh")
    return Check("widget", OK, str(path))


def run_checks(cfg: dict) -> list[Check]:
    return [
        check_store(),
        check_github(),
        check_claude(),
        check_hook(),
        check_jira_script(),
        check_calendar(cfg),
        check_launchd(cfg),
        check_widget(),
    ]
