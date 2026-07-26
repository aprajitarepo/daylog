# Architecture

## Repo layout

```
daylog/
├── install.sh              # one-shot setup: pipx install + hooks/reminders/widget prompts
├── daylog/                 # the CLI + all business logic
│   ├── cli.py               #   typer app, every `dl <command>`
│   ├── store.py, models.py  #   JSONL read/write, the Entry/Note data models
│   ├── analytics.py          #   weekly stats (capture rate, top items, focus blocks, ...)
│   ├── summary.py, standup.py, review.py  #   AI/template summaries + weekly insights
│   ├── view.py               #   `dl view` — the full HTML report
│   ├── calendar_sync.py      #   eventkit + outlook calendar backends
│   ├── github_sync.py        #   GitHub PRs (authored/reviewed/commented) via `gh`
│   ├── checkpoint.py          #   the 17:45 evening sweep orchestrator
│   ├── morning_brief.py       #   the Notes.app/email morning digest
│   ├── backfill.py            #   calendar/Claude-session/Jira/Outlook/Confluence backfill
│   ├── gapfill.py, infer.py   #   `dl fill` timeline + free-text parsing
│   └── scripts/                #   JXA helpers (fetch_calendar_events.jxa, write_note.jxa)
├── hooks/                   # Claude Code SessionStart/Stop/SessionEnd hook + installer
├── reminders/               # launchd plist templates + installer, cron doc for Linux
├── shortcuts/                # macOS Shortcuts quick-entry setup guide
├── widget/                   # Übersicht desktop widget + installer
├── .claude/commands/          # /daylog-standup, /daylog-review, /daylog-checkpoint,
│                              #   /daylog-backfill-jira, /daylog-outlook-checkpoint,
│                              #   /daylog-backfill-outlook, /daylog-confluence-checkpoint
├── .github/                  # CI (pytest + ruff on every PR), issue/PR templates
└── tests/                     # fixture-driven tests for every module above
```

## Data model

Two dataclasses (`daylog/models.py`) cover everything daylog stores:

- **`Entry`** — one block of logged time: `ts`, `duration_min`, `category`,
  `source`, `title`, plus `tags`, an optional `jira` key, and
  `needs_review`/`absorbed` flags. `source` is one of `manual`,
  `claude-code`, `jira`, `gapfill`, `calendar`, or a `backfill-*` variant of
  those — every entry always knows where it came from.
- **`Note`** — a freeform, undated action item: `text`, `created_at`,
  `done`/`done_at`. Deliberately not an `Entry` — notes aren't time-tracked
  work, so they're kept out of `dl view`/`dl standup` entirely (see
  [Notes / action items](FEATURES.md#notes--action-items)).

## Storage: JSONL, one file per day

`daylog/store.py` writes each day's entries to
`~/.daylog/data/YYYY-MM-DD.jsonl` — one JSON object per line, `Entry.to_dict()`
verbatim, `fcntl`-locked on every read/write so the hooks (which can fire
concurrently with a `dl` command you're running by hand) never corrupt a
file mid-write. Reading a range (`read_range`) is just reading N day-files
and merging — there's no index, no database; a day's file not existing reads
as an empty day rather than an error. `Note`s live separately, in a single
flat `~/.daylog/notes.json` (not per-day), since they aren't tied to a date
the way logged work is.

## Hook design

The Claude Code auto-capture hooks (`hooks/claude_session.py`, installed by
`hooks/install_hooks.py` into `~/.claude/settings.json`) capture time
incrementally rather than only at session end:

- **`SessionStart`** initializes per-session state.
- **`UserPromptSubmit`** marks the gap since the previous `Stop` as "waiting
  on you," discarding it if it's over 15 minutes (stepped away, lunch,
  overnight) so idle time never counts as work.
- **`Stop`** fires after every turn and flushes that turn's active time into
  today's `category: coding, source: claude-code` entry — created once
  accumulated time crosses `claude_capture.threshold_min`, then topped up on
  every later turn. A session left open for days still gets its time split
  correctly across each day it was actually active.
- **`SessionEnd`** does one last flush and cleans up.

Every hook follows the same rule as the rest of daylog's background paths:
**fail silent, log loud** — errors go to `~/.daylog/hook-errors.log`, never
to stderr of the Claude Code session that triggered them, so a bug in
daylog can never block or crash your actual work.

## Non-goals

No persistent background daemon, no cloud sync, no database. (`dl
morning-brief`'s launchd job polls every ~15 min, but that's launchd
spawning and reaping a short-lived process each interval, not a resident
daemon — same category as the existing gap-fill/checkpoint schedules, just
tighter. The desktop widget is the one GUI exception — see
[Desktop widget](FEATURES.md#desktop-widget).) See the build plan's
"Later / Ideas" section for what's still deliberately deferred
(idle-detection daemon, energy tagging, team mode, etc).
