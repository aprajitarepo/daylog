# Features

Deep-dives on everything daylog does, beyond the Quickstart in
[Install guide](INSTALL.md).

- [Quick-entry interface](#quick-entry-interface-no-terminal-needed)
- [Desktop widget](#desktop-widget)
- [Notes / action items](#notes--action-items)
- [Auto-capture: Claude Code sessions](#auto-capture-claude-code-sessions)
- [Gap-fill reminder](#gap-fill-reminder)
- [Calendar sweep](#calendar-sweep)
- [Evening checkpoint](#evening-checkpoint)
- [Confluence activity](#confluence-activity)
- [Morning brief](#morning-brief)
- [AI-polished summaries](#ai-polished-summaries)
- [Weekly analytics](#weekly-analytics)
- [Full HTML report](#full-html-report)
- [One-time backfill](#one-time-backfill)

## Quick-entry interface (no terminal needed)

Typing `dl log "..." -d 30 -c meeting` in a terminal is still friction. See
[shortcuts/README.md](../shortcuts/README.md) for a ~3-minute one-time setup
that wires `dl quicklog` into **macOS Shortcuts**, so logging becomes:
`⌘Space` → type the shortcut name → type one line → Enter. Optionally bind it
to a global keyboard shortcut so you don't even need Spotlight.

`dl quicklog` parses everything from one free-text string —
`"mtg design review 45m"` or `"PROJ-1234 fixed pruning bug 90m"` — inferring
duration, category, and Jira key so a single text field is enough. An
explicit duration token in the text (`45m`, `1h30m`) always wins over
whatever default would otherwise apply.

## Desktop widget

`./install.sh` prompts to set this up too. A floating desktop widget (via
[Übersicht](https://tracesof.net/uebersicht/)) that sits alongside macOS's
native Calendar/Weather widgets instead of looking like a foreign object:

<p align="center">
  <img src="images/widget-day.png" alt="daylog desktop widget showing today's captured hours, a category breakdown, an unfilled-gap nudge, and the Reload/Report/Standup buttons" width="360">
</p>

- **Day / Week / Notes toggle** — today's captured hours and category
  breakdown, this week's totals, or your pending notes/action items, with a
  small nudge if `dl fill` would find anything to fill
- **🎨 background style** — cycles Dark → Frosted → Glass → Transparent,
  persisted, so it can match your setup instead of sitting as one solid
  block among the native widgets
- **↻ Reload / ⤢ Report / 📋 Standup** — force-refresh, open the full `dl
  view` HTML report, or copy `dl standup --ai` to your clipboard (Day/Week
  only — hidden on the Notes tab, none of them apply there)
- **Inline logging** — a text box that runs `dl quicklog` directly from the
  desktop, no terminal needed; while an unfilled gap is showing, the same
  box backdates your entry into that gap's time slot instead of logging it
  at "now". A small 📝/⏱️ icon next to it toggles whether Enter adds a note
  instead — it follows the active tab automatically (see below)

See [widget/README.md](../widget/README.md) for the manual setup path,
customizing colors/position, and troubleshooting.

## Notes / action items

A quick, persistent place for freeform notes — "remember to follow up on X
from standup" — separate from time-tracked entries, so they don't pollute
`dl view`/`dl standup`/the day's actual work log:

```bash
dl note "follow up on X from standup"   # jot one
dl notes                                 # list pending ones
dl notes --all                           # include done ones too
dl note-done a1b2c3d4                    # mark one done, by the id `dl notes` prints
```

Stored as a single flat `~/.daylog/notes.json`, not per-day like
`Entry` — notes aren't tied to a particular date the way logged work is.

In the desktop widget, the **Notes** tab shows the same pending list with a
checkbox per row to mark done inline; the input box's 📝/⏱️ icon (or just
switching to the Notes tab, which sets it automatically) routes Enter to
`dl note` instead of `dl quicklog`. See [Desktop widget](#desktop-widget)
above.

## Auto-capture: Claude Code sessions

```bash
python3 hooks/install_hooks.py --dry-run   # see what it would change first
python3 hooks/install_hooks.py             # installs SessionStart + UserPromptSubmit + Stop + SessionEnd hooks
```

This merges four hooks into `~/.claude/settings.json` (backing up the
previous file first). Time is captured incrementally, not just when the
session finally ends — `Stop` fires after every turn (Claude finishing a
response), so each firing flushes that turn's active time into today's
`category: coding, source: claude-code` entry (creating it once accumulated
time crosses `claude_capture.threshold_min`, default 10 min, then topping it
up on every later turn). This means a session you keep open for days without
ever closing it still gets its time logged, split across each day it was
actually active in. Resuming a session (`claude --resume`) continues topping
up the same entry rather than forking a new one. `UserPromptSubmit` marks
the gap since the previous `Stop` as "waiting on you" and discards it if
it's over 15 min (stepped away, lunch, overnight) rather than counting it as
work; the time between a prompt landing and Claude's matching `Stop` is
always counted in full, no matter how long a turn's tool calls run.
`SessionEnd` just runs one last flush and cleans up. The entry is titled
from the project directory and a summary of your first prompt.
The hook fails silently on any error — problems go to
`~/.daylog/hook-errors.log`, never to your Claude Code session.

To remove: `python3 hooks/install_hooks.py --uninstall`.

## Gap-fill reminder

```bash
python3 reminders/install_reminders.py --load
```

Installs the `launchd` agents (writes them either way; `--load` also starts
them running):

- **17:45** — the evening checkpoint (`dl checkpoint`): calendar sweep +
  GitHub PRs (authored/reviewed/commented) + (optionally) Jira, then
  regenerates the AI summary — see [Evening checkpoint](#evening-checkpoint)
  below
- **18:00** — gap-fill reminder (`dl fill --notify`), a macOS notification
  like *"3.5 hrs captured, ~4 hrs unaccounted. Run `dl fill` to fill gaps."*
- **morning brief** (opt-in, `--morning-brief`) — polls every ~15 min, see
  [Morning brief](#morning-brief) below

Run `dl fill` any time (not just from the reminder) to see today's timeline
and fill gaps one line at a time:

```
09:00–10:30  ▓ coding      Claude Code: webhooks-service (auto)
10:30–12:00  ░ ── gap ──   (90 min)
[Enter=skip] 10:30–12:00 was: mtg design review
```

Gaps under 15 minutes are auto-ignored. On Linux, see
[reminders/daylog-cron.md](../reminders/daylog-cron.md) for the cron
equivalent.

## Calendar sweep

`dl fill` always runs a quick calendar sync first if the calendar part of
today's 17:45 checkpoint hasn't happened yet (laptop asleep, etc — this lazy
fallback only covers calendar, not the GitHub/Jira parts of the checkpoint),
so this is optional to run by hand:

```bash
dl calendar-sync                          # today
dl calendar-sync --from 2026-07-01 --to 2026-07-07   # a range
```

Declined events, all-day events, future events, and titles matching
`calendar_sync.ignore_titles` (defaults: focus/lunch/blocker/hold) are
skipped. If a manual entry already overlaps a calendar event, the manual
entry wins — its context is richer, and the calendar event is marked
absorbed so re-syncing never duplicates it. This dedup/skip logic
(`calendar_sync.sync_day`) is backend-agnostic — both backends below feed it
the same raw event shape.

**Default backend: macOS Calendar.app** (`calendar_sync.backend: "eventkit"`)
via a small JXA script (`daylog/scripts/fetch_calendar_events.jxa`); the
first run will prompt for Calendar access permission. Declined-event
detection is best-effort (see the comment at the top of that script). This
only sees events that are actually *in* Calendar.app — if your Outlook
meetings aren't routed there (no Exchange/Internet account added in System
Settings → Internet Accounts), they won't show up here at all.

Calendar.app's AppleScript `.whose()` date-range query is a linear scan, not
an indexed lookup — on calendars with a lot of (recurring) events it can take
well over a minute, and varies run to run. If `dl calendar-sync` reports `0
new entries` even though events exist for the day, raise
`calendar_sync.eventkit_timeout_sec` (default `120`) in `config.yaml` — the
subprocess was silently timing out before Calendar.app answered, which looks
identical to "no events found."

**Outlook/Microsoft 365 backend** (`calendar_sync.backend: "outlook"`) pulls
directly from Outlook via the Microsoft 365 MCP connector instead, for when
your meetings live there and aren't synced into Calendar.app. Unlike the
eventkit backend, this can't run as a plain synchronous subprocess — it's a
headless-Claude step (`.claude/commands/daylog-outlook-checkpoint.md`, same
shape as the Jira step below), run via `/daylog-outlook-checkpoint`
interactively, or unattended as part of `dl checkpoint` once you set
`checkpoint.outlook_skip_permissions: true`. **Run it interactively first**
and check the entries with `dl day` before trusting it unattended — the
exact Microsoft 365 MCP query shape needs verifying against a live session.
For historical data, `/daylog-backfill-outlook` is the range counterpart —
see [One-time backfill](#one-time-backfill). `icalBuddy` remains a
documented-but-unwired third option if neither of the above fits your setup.

## Evening checkpoint

`dl checkpoint` runs at 17:45 (the same launchd slot as the calendar sweep —
it's a superset of it) and pulls three things into the log before the 18:00
gap-fill reminder fires:

```bash
dl checkpoint            # calendar + GitHub PRs (authored/reviewed/commented) + (optionally) Jira, then regenerates the AI summary
```

1. **Calendar** — same as `dl calendar-sync` (eventkit), or the Outlook
   headless step if that backend is configured.
2. **GitHub PRs** — fully automatic, no setup needed beyond an authenticated
   `gh` CLI. Logs PRs you opened, reviewed, and commented on today as
   separate entries (`category: coding`/`review`, `source: github`) — a PR
   you both opened and later commented on produces two entries, since
   they're different pieces of work. Each is keyed on `{pr_url}#{action}` so
   re-running never duplicates any one of them. Duration is a guess per
   action (`github_sync.authored_duration_min`/`review_duration_min`/
   `comment_duration_min`) and flagged `~` needs-review, same as backfilled
   Jira entries — fix with `dl edit`.
3. **Jira ticket activity** — off by default. This one needs the Atlassian
   MCP connector, and there's no one around at 17:45 to approve an MCP tool
   prompt, so by default it safely does nothing (verified: it detects the
   missing permission and stops, rather than hanging or guessing at data —
   see `~/.daylog/checkpoint.log`). To actually make it run unattended, set
   `checkpoint.jira_skip_permissions: true` in `~/.daylog/config.yaml`
   (`install.sh` offers to do this for you). This adds
   `--dangerously-skip-permissions` to that one specific headless `claude -p`
   call — only that call, not your normal interactive Claude Code sessions —
   so only enable it if you're comfortable with unattended MCP tool use on a
   timer. Prefer to review what it's about to import first? Leave this off
   and run `/daylog-backfill-jira` yourself instead.

   **Or skip the tradeoff entirely.** `scripts/jira-sync.sh` does the same
   pull over the plain Jira REST API with an account API token, so unattended
   sync needs no permission bypass at all:

   ```bash
   ./scripts/jira-sync.sh setup    # site(s), email, token -> Keychain
   ./scripts/jira-sync.sh sync     # -> dl import-events --source jira
   ```

   It also fixes two things the MCP path can't guarantee. It filters the
   changelog by *your* account id, so a ticket a bot or a colleague touched
   never becomes your entry — a real hazard, since Jira automations that bump
   a field nightly would otherwise log you an hour a day on a ticket you only
   watch. And it queries **every** configured site, reporting any it can't
   reach, rather than returning a quiet zero when a site was never granted.
   One Atlassian API token is account-level, so it covers all your sites.

After all three, it regenerates today's AI summary (`dl summary --ai`) so
it reflects the newly-pulled data.

## Confluence activity

Not part of the automated checkpoint (same reasoning as Jira's off-by-default
stance — no one to approve MCP prompts unattended, and this one's less
time-sensitive than a same-day pull). Run it yourself when you want today's
Confluence activity folded in:

```
/daylog-confluence-checkpoint
```

Pulls pages you edited and pages you commented on today via the Atlassian
MCP connector, into `dl import-events --source confluence`. Entries default
to 25 minutes (edited) / 15 minutes (commented) and show a `~` marker in
`dl day`, same as backfilled Jira entries — fix with `dl edit`.

## Morning brief

Off by default; `install.sh` offers to set it up. Delivers yesterday's
AI-polished standup (same content as `dl standup --ai`, just yesterday only)
straight into **Notes.app** each morning, so it's waiting for you when you
open your laptop — no command to remember, no copy-paste. On a Monday
morning this covers Friday through Sunday instead of just Friday, so
weekend-logged work isn't silently dropped (`daylog/standup.py::previous_period_dates`).

```bash
dl morning-brief          # runs it right now, by hand
```

This doesn't fire at a fixed clock time — a launchd job polls `dl
morning-brief` roughly every 15 minutes (`reminders/com.daylog.morningbrief.plist.template`,
`StartInterval`, not `StartCalendarInterval`), and the command itself decides
whether to actually send: no-ops if already sent today, or if it's before
`morning_brief.earliest_hour` (default 6am, guards against a spurious early
wake). This means it goes out shortly after your laptop is next actually
awake, rather than possibly firing into a sleeping machine at a fixed hour.
A failed send (Notes.app scripting hiccup, network blip) isn't marked as
sent, so the next poll retries automatically rather than silently giving up
for the day.

```bash
python3 reminders/install_reminders.py --load --morning-brief   # installs the poller (still off until enabled below)
```

**Run `dl morning-brief` by hand once and check Notes.app before trusting the
unattended poller** — the Notes.app AppleScript/JXA integration
(`daylog/scripts/write_note.jxa`) needs a live check on your machine (first
run may prompt for Automation permission).

Prefer email instead of Notes? Set in `~/.daylog/config.yaml`:

```yaml
morning_brief:
  enabled: true
  delivery: email
  recipient_email: you@example.com
```

Email delivery goes through the Gmail MCP connector via the same headless-
Claude pattern as the Jira/Outlook checkpoints, so it needs
`morning_brief.email_skip_permissions: true` to actually send unattended —
same unattended-MCP-tool-use tradeoff as `checkpoint.jira_skip_permissions`,
off by default.

## AI-polished summaries

```bash
dl summary            # template version, always available
dl summary --ai        # Claude-polished, falls back to template automatically
dl standup --ai        # yesterday + today, same AI polish, copy-paste ready
```

`dl summary --ai` / `dl standup --ai` shell out to headless `claude -p` with
your day's entries plus pre-computed stats (the model never does arithmetic
— Python computes every number). The prompt
(`.claude/commands/daylog-standup.md`) is written to read like a person
recalling their day, not a report generated by a script — no
"GitHub"/"Claude Code sessions" tool-internal labels leak into the output,
related entries (a PR, its review comments, the coding session that
produced it) are merged into one bullet about what actually got done, and
no time information ever appears. If Claude Code isn't installed, times
out, or fails, it silently falls back to the template version — this
command never errors out because of the AI layer. `dl fill` triggers this
automatically when you finish filling gaps, so your standup is pre-written
by morning.

`dl review --ai` (`.claude/commands/daylog-review.md`) generates
qualitative weekly pattern-spotting prose ("your Wednesdays are
meeting-heavy..."). In practice the concrete numbers in
[`dl view --week`](#full-html-report) — day-by-day trend, top tickets,
meeting load, focus blocks — turned out more useful than the narrative, so
`dl view --week` doesn't call this automatically anymore; run `dl review
--ai` directly if you still want the prose version.

## Weekly analytics

```bash
dl week            # this week
dl week --prev      # last week
dl week --compare   # this week vs last week deltas
```

Shows capture rate (captured vs. scheduled working hours), a category
breakdown with bar charts, top 5 work items by time, longest focus block per
day, and meeting load by weekday.

For a **day-by-day** category trend (not just one aggregated week total)
plus **Jira completion tracking** — which tickets actually closed this week
vs. were only touched — see `dl view --week` below, which renders both as a
proper HTML page. Completion tracking works by tagging entries whose Jira
sync captured a Done/Closed/Resolved-style transition
(`daylog/backfill.py::import_jira_events`, tag `jira-status:done`) — it only
covers Jira-linked work with a captured transition; daylog tracks time
spent, not task status in general, so untagged/non-Jira entries can't be
classified as done or not.

## Full HTML report

```bash
dl view            # today: stats, a Fri-today/yesterday-today day-by-day
                     # breakdown, and AI insights
dl view --week      # this week: stats, day-by-day trend, where your time went
                     # (top tickets/projects), meeting load by weekday,
                     # longest focus block per day, and Jira completion
dl view --week --prev   # same report, but for last week instead of this week
dl view --no-open   # write ~/.daylog/state/view.html without opening a browser
```

A properly-typeset page instead of squinting at terminal/widget output —
built for the desktop widget's Report button, but works standalone too.

<p align="center">
  <img src="images/report-day.png" alt="dl view day report: captured hours, a category breakdown, a day-by-day bar for the previous period, and an Insights section with the standup recap" width="560">
</p>

The **day** view covers today plus the same "previous period" window as `dl
standup --ai` — just yesterday most days, but Friday through today on a
Sat/Sun/Mon report, so weekend-logged work isn't dropped
(`daylog/standup.py::previous_period_dates`). Both the day-by-day breakdown
and the AI Insights section (reuses the same prompt as `dl standup --ai`, so
it reads like a real recap, not a report) span that window. The **week**
view deliberately has no AI section — the pattern-spotting prose ("meeting-
heavy vs. deep-work days") wasn't useful in practice, and the sections above
already cover the same ground with real numbers instead of narrative, and
the page opens near-instantly since it skips the AI call entirely.

## One-time backfill

New to daylog? Recover the last week so analytics have real data from day one:

```bash
dl backfill --days 7
```

Runs calendar backfill (only if `calendar_sync.backend` is `eventkit` — see
below if it's `outlook`), a walk of your local Claude Code session history
(`~/.claude/projects/`), and GitHub PR activity (`gh` CLI, no MCP needed)
automatically. Jira and Outlook need their MCP connectors, so they're
separate steps you run interactively inside Claude Code:

```
/daylog-backfill-jira
/daylog-backfill-outlook
```

which call `dl import-events --source jira` / `--source outlook` under the
hood. Backfilled entries needing a duration guess show a `~` marker in `dl
day` until you fix it: `dl edit <entry-id> -d 90`. Weeks containing
backfilled data show a footnote in `dl week` noting the capture rate isn't
comparable to a live-tracked week. Everything here is idempotent —
re-running `dl backfill` (or either slash command) never duplicates entries.

**Backfilling just one source for a specific range?**

```bash
dl github-sync --since 2026-07-10    # GitHub PRs updated on/after this date, each landed on its real day
dl calendar-sync --from 2026-07-10 --to 2026-07-17   # only works with the eventkit backend — see below for outlook
```

If `dl calendar-sync --from ...` reports 0 new entries and your meetings
live in Outlook, not macOS Calendar.app, that's expected — the default
`eventkit` backend only sees what's actually in Calendar.app. Switch to the
Outlook backend and use its own backfill command instead:

```yaml
# ~/.daylog/config.yaml
calendar_sync:
  backend: outlook
```

```
/daylog-backfill-outlook
```
