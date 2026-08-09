<h1 align="center">daylog</h1>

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

It's 9:58 on Monday. Standup starts in two minutes. What did you actually do on Friday?

You open Jira. Three tickets. That's… not the week you had. Where are the two hours you spent unblocking someone in a call? The debugging session that never became a PR? The design doc you talked through twice?

**That work is real. It just leaves no trace.**

daylog quietly collects all of it — the stuff your tools know about *and* the stuff only you do — into one plain-text timeline on your laptop. Then it writes your standup, your weekly update, and eventually your promo doc.

## The whole thing, start to finish

![daylog feature tour](docs/images/widget-demo.gif)

*The widget is macOS. Everything it's doing — logging, gap detection, weekly rollups, the report — is the CLI underneath, and that runs anywhere Python does.*

---

## Try it in 60 seconds

```bash
git clone https://github.com/aparajita-bits/daylog.git
cd daylog && ./install.sh
```

Then live your normal day:

```bash
dl log "debugged the webhook retry storm with Priya" -d 45
```

That's the whole learning curve. One command. Everything else is optional.

---

## The standup tax

Be honest about what standup is. Twelve people, ninety seconds each, half the room on mute reading Slack. Nobody will remember your update by lunch.

And yet you still pay for it every morning — five minutes of scrolling Jira, Slack and your own branches, trying to reconstruct a day you already lived. The meeting is cheap. **The remembering is what costs you.**

That's the part daylog deletes. Not the ritual — the reconstruction.

```
$ dl standup --ai

Since Friday:
• Shipped notifications v2 behind a flag (PLAT-245) — template
  rendering and batching both landed
• Reviewed Sam's PR on the retry backoff, left comments on the
  dead-letter path
• Design review for notifications v2 (1h, mostly alignment on
  the batching window)

Today:
• Finishing the rate limiter's config API, then opening the PR
• Picking up the calendar sync bug — events with no end time crash the parser
```

One command, zero writing. On a Monday it says *"Since Friday"* and folds the whole weekend-adjacent stretch in on its own, so nothing quietly drops off the end of last week.

Copy, paste, and you're done standing up. (On macOS the widget's **Standup** button does the same thing and drops it straight on your clipboard — no terminal at all.)

That same recap is waiting at the bottom of your day report, with the numbers that back it up:

![dl view day report, showing stats, day-by-day bars and the Insights standup](docs/images/report-day.png)

And by Friday, the same data has already written the weekly version:

![dl view --week HTML report](docs/images/report-week.png)

Hours by category, what you actually shipped, day-by-day trends, meeting load, your longest focus block, which tickets you closed. Runs anywhere Python does.

---

## The commands you'll actually use

| Command | What it does |
| --- | --- |
| `dl log "..." -d 30` | Log something. This is 90% of daily use. |
| `dl standup --ai` | Yesterday + today, ready to paste |
| `dl day` | What today looks like so far |
| `dl week` | Your week at a glance |
| `dl view --week` | Full HTML report in your browser |
| `dl note "..."` | Park a P1 you must not forget — shown on the widget, never counted as logged hours |
| `dl fill` | Fill in the gaps it spotted |

There are more, but you don't need them yet. `dl --help` when you do.

---

## Everything it does

Every source lands in one plain-text timeline. Everything you get back is generated from that one timeline.

![How daylog works: GitHub, Jira, calendar, Claude Code and your own one-liners flow into one local timeline, which produces the standup, reports, widget and morning brief](docs/images/at-a-glance.svg)

**Capture — mostly without you**

| | |
| --- | --- |
| **Claude Code sessions** | A hook logs what you worked on and for how long, per project, automatically |
| **Calendar sweep** | Pulls the day's meetings in, skips all-day blocks, declines and your ignore-list |
| **GitHub activity** | PRs you opened, reviewed, or commented on become entries |
| **Jira + Confluence** | Tickets you moved and pages you edited or commented on |
| **Gap detection** | Notices uncaptured time and asks you about it once, in the evening |
| **One-time backfill** | Already been working for weeks? Pull the history in retroactively |

**Log the rest in seconds**

| | |
| --- | --- |
| **Widget text box** | Type one line, no terminal, no context switch *(macOS)* |
| **Timer** | Start the stopwatch, stop it when you're done *(macOS)* |
| **Spotlight / Shortcuts** | `dl quicklog` is built to be bound to a hotkey |
| **Notes** | Quick P1s you can't afford to forget, sitting on the widget where you'll see them — and never counted as logged hours |

**Get it back out**

| | |
| --- | --- |
| **AI standups** | Yesterday + today as prose, not a tool dump |
| **Weekly analytics** | Hours by category, top tickets, meeting load, focus blocks |
| **Full HTML report** | The whole week in your browser, one click from the widget |
| **Morning brief** | Tomorrow's plan waiting in Notes.app or your inbox *(macOS)* |
| **Evening checkpoint** | Sweeps every source at 17:45 so the day closes itself |

→ [How each one works](docs/FEATURES.md)

---

## A day with daylog

**9:58 AM** — Standup in two minutes. `dl standup --ai`, copy, paste. You wrote nothing.

**11:30 AM** — You merge a PR, close a ticket, sit through a meeting. daylog picks all three up on its own. You do nothing.

**2:00 PM** — A 40-minute hallway conversation that changed the whole approach. No ticket, no PR, no trace. You log it in five seconds and forget about it:

```bash
dl log "convinced the team to drop the queue layer" -d 40
```

**6:30 PM** — A gentle nudge: *"3 hours unaccounted — what happened?"* You fill it in or you ignore it. Your call.

**Friday** — The weekly report. You didn't build it, you just open it.

**Six months later** — Review season. You don't reconstruct anything. It's all just… there.

---

## Yours, and only yours

Plain text files on your machine. No cloud, no account, no telemetry, no signup. `cat` them if you're curious. Delete them if you're done.

---

## Does it work on my machine?

The CLI is plain Python and runs anywhere. macOS gets the desktop extras.

| | macOS | Linux / Windows |
| --- | --- | --- |
| CLI + AI standups | ✅ | ✅ |
| GitHub / Jira / Confluence sync | ✅ | ✅ |
| Calendar sync (Outlook) | ✅ | ✅ |
| Calendar sync (Calendar.app) | ✅ | ❌ |
| Desktop widget | ✅ | ❌ |
| Morning brief → Notes.app | ✅ | ❌ (email instead) |
| Evening gap-fill nudge | ✅ | ⚠️ via cron |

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
If daylog saves you one Monday morning, ⭐ it so the next person finds it.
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
