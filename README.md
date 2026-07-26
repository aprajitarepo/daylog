# daylog

[![Website](https://img.shields.io/badge/website-aparajita--bits.github.io%2Fdaylog-a8672a)](https://aparajita-bits.github.io/daylog/)
[![CI](https://github.com/aparajita-bits/daylog/actions/workflows/ci.yml/badge.svg)](https://github.com/aparajita-bits/daylog/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![macOS-first](https://img.shields.io/badge/platform-macOS--first-lightgrey.svg)

Your tools already know what you did today. But none of them know what you *actually* did — the hallway debug session, the 40-minute call that had no ticket, the three hours explaining the same architecture twice. That work disappears. By review season, you're reconstructing months from memory and Jira links.

daylog captures it all — auto-pulled and manual — into one local timeline. The same data gives you a standup this morning, a report this Friday, and a complete work history by review season — without ever sitting down to write any of it.

![daylog at a glance](docs/images/at-a-glance.svg)

---

## How it works

1. **It watches your tools** — GitHub PRs, Jira tickets, calendar meetings, Claude Code sessions get pulled in automatically
2. **You add the rest** — one-line entries for anything without a paper trail
3. **It fills gaps** — a gentle evening nudge: "3 hours unaccounted, what happened?"
4. **It writes for you** — AI turns raw entries into polished summaries, not tool dumps
5. **It accumulates** — days become weeks become months of structured history
6. **It stays on your machine** — plain text files, no cloud, no account, no telemetry

---

## What it gives you

### Your data, always visible

![daylog desktop widget](docs/images/widget-week.png)

![dl view --week HTML report](docs/images/report-week.png)

A desktop widget shows today's captured hours and category breakdown alongside your native macOS widgets. Need more detail? One click opens a full weekly report — hours by category, top items, day-by-day trends, focus blocks. No command to remember.

### A standup ready to paste

One command in the morning. No scrambling, no checking three tools. Copy, paste, done.

```
$ dl standup --ai

Yesterday:
• Paired with John on the log-investigation agent — got the timeline
  reconstruction working end-to-end
• Reviewed Ana's PR on the auth token refresh logic, left comments
  on the retry backoff
• Design review for the new onboarding flow (45 min, mostly alignment
  on the progressive disclosure approach)

Today:
• Finishing the agent's error-handling path, then opening the PR
• Picking up the calendar sync bug — events with no end time crash the parser
```

### Notes that don't pollute your log

Not everything is time-tracked work. `dl note "follow up with Ana on the retry backoff"` jots down a quick action item, kept in its own list (`dl notes`) — separate from the day's logged entries, so standups and reports stay about what you actually worked on, not your to-dos.

### A work history that builds itself

Every day adds a layer. After a few months: a searchable, structured record of everything you shipped, reviewed, discussed, and debugged — ready for a promo doc, a 1:1, or a "what did I do in Q2?" moment.

---

## Platform support

The core CLI is pure Python and works everywhere. macOS gets the extras:

| Feature | macOS | Linux/Windows |
| --- | --- | --- |
| Core CLI + AI standups | ✅ | ✅ |
| GitHub / Jira / Confluence sync | ✅ | ✅ |
| Calendar sync (Outlook backend) | ✅ | ✅ |
| Calendar sync (Calendar.app) | ✅ | ❌ |
| Desktop widget (Übersicht) | ✅ | ❌ |
| Morning brief → Notes.app | ✅ | ❌ (use email) |
| Gap-fill reminders (launchd) | ✅ | ⚠️ cron equivalent |

→ [Full platform details](docs/PLATFORM.md)

---

## Get started

```bash
git clone https://github.com/aparajita-bits/daylog.git
cd daylog && ./install.sh
```

→ [Full install guide](docs/INSTALL.md) — manual path, pipx vs venv, what's optional, platform setup

---

## Documentation

| Doc | What's in it |
| --- | --- |
| [Install guide](docs/INSTALL.md) | Full install walkthrough, quickstart commands, what's optional |
| [Features](docs/FEATURES.md) | Deep-dives: Claude Code hooks, calendar sync, notes/action items, evening checkpoint, gap-fill, widget |
| [Configuration](docs/CONFIGURATION.md) | Every `config.yaml` key, what it does, defaults |
| [Architecture](docs/ARCHITECTURE.md) | Repo layout, data model, hook design, JSONL schema |
| [Contributing](CONTRIBUTING.md) | How to contribute, CI, issue templates |

---

## Star History

<p align="center">
  <a href="https://star-history.com/#aparajita-bits/daylog&Date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date" />
      <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date" width="600">
    </picture>
  </a>
</p>
