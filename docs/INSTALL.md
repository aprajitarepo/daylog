# Install guide

## Quickstart

```bash
git clone <this repo>
cd daylog && ./install.sh
```

That's the whole setup — installs `dl` on PATH via `pipx`, then prompts for
the optional pieces (Claude Code hooks, launchd reminders, morning-brief
poller, desktop widget). Idempotent, so `git pull && ./install.sh` just
upgrades in place. Pass `--yes` to accept the recommended default for every
prompt (except the unattended-MCP settings, which are always asked
explicitly since they're a real tradeoff, not a convenience default — see
[Features](FEATURES.md#evening-checkpoint) for what that means).

Two things it deliberately leaves to you, since they need a human in the
loop: run `dl calendar-sync` once yourself (macOS will prompt for Calendar
access), and set up the [Shortcuts.app quick-entry flow](../shortcuts/README.md)
(~3 min, GUI-only, can't be scripted).

## Connecting your tools

Each source needs its own one-time auth. Every one of them **fails soft** —
an unauthenticated source contributes nothing rather than erroring — so run
`dl doctor` afterwards to see what's actually reachable.

| Source | One-time setup |
| --- | --- |
| **GitHub** | `gh auth login` — needs the `repo` and `read:org` scopes. Without this, PR capture silently logs nothing. |
| **Jira / Confluence** | Either the Atlassian MCP connector in Claude Code (zero setup, but see [the unattended tradeoff](FEATURES.md#evening-checkpoint)), or `./scripts/jira-sync.sh setup` for a deterministic path that needs no permission bypass. |
| **Calendar** | `dl calendar-sync` once, and approve the macOS prompt. |
| **Claude Code** | `python3 hooks/install_hooks.py` (install.sh offers this). |

```bash
dl doctor     # what each integration can actually reach
```

Two gotchas worth knowing for GitHub: `gh` supports multiple hosts but daylog
queries the **default** one, so GitHub Enterprise work needs that host set as
default; and org repos behind SAML SSO need the token authorized for the org,
or searches quietly return fewer results.

Once installed, try it out:

```bash
dl log "paired with a teammate on the AI agent for log investigation" -d 30 -c discussion
dl jira PROJ-1234 -d 90        # shortcut: coding time against a ticket
dl day                          # today's timeline
dl standup --ai                 # yesterday + today, AI-polished, copy-paste ready
dl week                         # this week's analytics with bar charts
dl view --week                  # a full HTML report: day-by-day trend, top tickets, Jira completion
```

<p align="center">
  <img src="images/report-week.png" alt="dl view --week HTML report showing stats, a day-by-day category trend, and where your time went" width="520">
</p>

New to daylog and want analytics to have real data from day one? See
[One-time backfill](FEATURES.md#one-time-backfill) in the Features doc.

## Prefer to do it by hand, or don't have `pipx`?

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
export PATH="$PWD/.venv/bin:$PATH"   # or symlink `dl` onto your PATH
dl day   # should print "No entries for <today>" — you're set up
```

Then run `python3 hooks/install_hooks.py` and
`python3 reminders/install_reminders.py --load` yourself if you want those.

## What's optional

`install.sh` walks through these prompts; each is independently skippable
and safe to install later by re-running `./install.sh` or the underlying
script directly:

- **Claude Code auto-capture hooks** — `python3 hooks/install_hooks.py`
- **Gap-fill / evening-checkpoint reminders** (launchd) —
  `python3 reminders/install_reminders.py --load`
- **Morning-brief poller** (off by default) —
  `python3 reminders/install_reminders.py --load --morning-brief`
- **Desktop widget** (Übersicht) — see [widget/README.md](../widget/README.md)

See [Features](FEATURES.md) for what each of these actually does once
installed, and [Platform support](PLATFORM.md) for what's macOS-only versus
what works everywhere.
