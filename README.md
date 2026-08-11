<h1 align="center">
  <img alt="dayLog" src="docs/images/wordmark.svg" width="300">
</h1>

<p align="center"><b>Where did your day actually go?</b><br>
A tiny local tool that remembers your work so you don't have to.</p>

<p align="center">
<a href="https://aparajita-bits.github.io/daylog/"><img src="https://img.shields.io/badge/website-aparajita--bits.github.io%2Fdaylog-a8672a" alt="Website"></a>
<a href="https://github.com/aparajita-bits/daylog/actions/workflows/ci.yml"><img src="https://github.com/aparajita-bits/daylog/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
<img src="https://img.shields.io/badge/python-3.11%2B-blue.svg" alt="Python 3.11+">
<img src="https://img.shields.io/badge/platform-macOS--first-lightgrey.svg" alt="macOS-first">
</p>

---

It's 9:58 on Monday. Standup in two minutes. What did you actually do on Friday?

You open Jira. Three tickets. That's… not the week you had. Where are the two hours unblocking someone on a call? The debugging session that never became a PR? The design doc you talked through twice?

**That work is real. It just leaves no trace.** dayLog collects all of it — what your tools know *and* what only you do — into one plain-text timeline on your laptop, then writes your standup from it.

![dayLog: logging a line, the standup being written, and the report opening](docs/images/widget-demo.gif)

*The widget is macOS-only. Everything it's doing is the `dl` command underneath, so Linux and Windows get all of it from the terminal.*

→ **[Watch the full tour](docs/images/widget-tour.gif)** (27s: auto-capture, gap detection, the timer, Week, Notes)

---

## Try it in 60 seconds

```bash
git clone https://github.com/aparajita-bits/daylog.git
cd daylog && ./install.sh
```

Then just live your day:

```bash
dl log "debugged the webhook retry storm with Priya" -d 45
```

That's the whole learning curve.

---

## Everything it does

![How dayLog works: GitHub, Jira, calendar, Claude Code and your own one-liners flow into one local timeline, which produces the standup, reports, widget and morning brief](docs/images/at-a-glance.svg)

**Four sources fill it in on their own** — GitHub, Jira & Confluence, your calendar, and Claude Code sessions. You only type the fifth: the one-liners for work that leaves no paper trail. Uncaptured time gets one gentle nudge in the evening.

**Everything on the right comes from that one file** — and nothing is uploaded.

Each source needs a one-time connection (`gh auth login`, an Atlassian connector or API token, Calendar access), and every one of them fails soft. So **`dl doctor`** reports what's actually reachable, rather than letting a disconnected source look like a quiet day.

→ [How each one works](docs/FEATURES.md) · [Connecting your tools](docs/INSTALL.md#connecting-your-tools)

---

## The standup tax

Twelve people, ninety seconds each, half the room on mute reading Slack. Nobody remembers your update by lunch — and you still spent five minutes beforehand reconstructing a day you already lived. **The meeting is cheap. The remembering is what costs you.**

**Two ways to get it — neither of them writing:**

| | |
| --- | --- |
| **No terminal** | Hit **Standup** on the widget — it's on your clipboard, ready to paste. **Report** opens the full day or week the same way. |
| **Terminal** | `dl standup --ai` · `dl view --week` |

Logging works the same both ways: type into the widget's box, or `dl log "..."` if a terminal is already open.

On a Monday it says *"Since Friday"* and folds the weekend in, so nothing drops off the end of last week. The same recap sits in your day report, with the hours attached:

![The Insights section of a dayLog day report: a Since Friday and Today breakdown with durations and ticket keys against each item](docs/images/standup.png)

**You didn't write, remember, or reconstruct any of it.** That's the plain version; `--ai` reads it back as prose instead of a list.

---

## The commands you'll actually use

| Command | What it does |
| --- | --- |
| `dl log "..." -d 30` | Log something. 90% of daily use. |
| `dl standup --ai` | Last working day + today, ready to paste |
| `dl day` / `dl week` | Where your time went |
| `dl view --week` | Full HTML report in your browser |
| `dl note "..."` | A P1 you must not forget — shown on the widget, never logged as hours |
| `dl fill` | Fill in the gaps it spotted |
| `dl doctor` | What each integration can actually reach |

Each has a macOS widget equivalent, plus a **Notes** tab and a stopwatch. `dl --help` for the rest.

---

## Does it work on my machine?

The CLI is plain Python and runs anywhere. macOS gets the desktop extras.

| | macOS | Linux / Windows |
| --- | --- | --- |
| CLI + AI standups · GitHub / Jira / Confluence · Outlook calendar | ✅ | ✅ |
| Calendar.app sync · desktop widget · morning brief → Notes.app | ✅ | ❌ |
| Evening gap-fill nudge | ✅ | ⚠️ via cron |

Plain text files on your machine. No cloud, no account, no telemetry. `cat` them if you're curious, delete them if you're done.

→ [Platform details](docs/PLATFORM.md) · [Full install guide](docs/INSTALL.md)

---

## Go deeper

| Doc | What's inside |
| --- | --- |
| [Install](docs/INSTALL.md) | Full walkthrough, pipx vs venv, what's optional |
| [Features](docs/FEATURES.md) | Claude Code hooks, calendar sync, checkpoints, gap-fill, widget |
| [Configuration](docs/CONFIGURATION.md) | Every `config.yaml` key and what it does |
| [Architecture](docs/ARCHITECTURE.md) | Repo layout, data model, JSONL schema |
| [Contributing](CONTRIBUTING.md) | PRs welcome — here's how |

---

<p align="center">
If dayLog saves you one Monday morning, ⭐ it so the next person finds it.
</p>

<p align="center">
  <a href="https://star-history.com/#aparajita-bits/daylog&Date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date" />
      <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=aparajita-bits/daylog&type=Date" width="600">
    </picture>
  </a>
</p>
