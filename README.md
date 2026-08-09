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

It's 9:58 on Monday. Standup starts in two minutes. What did you actually do on Friday?

You open Jira. Three tickets. That's… not the week you had. Where are the two hours you spent unblocking someone in a call? The debugging session that never became a PR? The design doc you talked through twice?

**That work is real. It just leaves no trace.**

dayLog quietly collects all of it — the stuff your tools know about *and* the stuff only you do — into one plain-text timeline on your laptop. Then it writes your standup, your weekly update, and eventually your promo doc.

## The whole thing, start to finish

![daylog feature tour](docs/images/widget-demo.gif)

*The desktop widget shown here is macOS-only. Everything it's doing, though — logging, gap detection, weekly rollups, the report — is really the `dl` command underneath, so Linux and Windows get all of it from the terminal.*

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

## Everything it does

![How dayLog works: GitHub, Jira, calendar, Claude Code and your own one-liners flow into one local timeline, which produces the standup, reports, widget and morning brief](docs/images/at-a-glance.svg)

**Four sources fill it in on their own** — GitHub PRs you opened or reviewed; Jira tickets you moved and Confluence pages you touched; the meetings you actually attended; and Claude Code sessions, logged per project by a hook. You only ever type the fifth: the one-liners for work that leaves no paper trail.

**It notices what's missing.** Uncaptured time gets one gentle nudge in the evening — not a nag, and never a timer you have to remember to start.

**Everything on the right is generated from that one file.** Standups, the day and week reports, the widget, the morning brief. Nothing lives anywhere else, and nothing is uploaded.

A few things run on their own schedule: an evening checkpoint sweeps every source at 17:45, a morning brief lands in Notes.app or your inbox, and a one-time backfill pulls in history if you've already been working for weeks.

→ [How each one works](docs/FEATURES.md)

---

## The standup tax

Be honest about what standup is. Twelve people, ninety seconds each, half the room on mute reading Slack. Nobody will remember your update by lunch.

And yet you still pay for it every morning — five minutes of scrolling Jira, Slack and your own branches, trying to reconstruct a day you already lived. The meeting is cheap. **The remembering is what costs you.**

That's the part dayLog deletes. Not the ritual — the reconstruction.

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

The same recap is already sitting in your day report, with the hours attached to each line:

![The Insights section of a dayLog day report: a Since Friday and Today breakdown with durations and ticket keys against each item](docs/images/standup.png)

**You did not write, remember, or reconstruct any of it.** That's five minutes back, every single morning, on a meeting you were going to sit through anyway.

---

## The commands you'll actually use

| Command | What it does |
| --- | --- |
| `dl log "..." -d 30` | Log something. This is 90% of daily use. |
| `dl standup --ai` | Your last working day + today, ready to paste |
| `dl day` | What today looks like so far |
| `dl week` | Your week at a glance |
| `dl view --week` | Full HTML report in your browser |
| `dl note "..."` | Park a P1 you must not forget — shown on the widget, never counted as logged hours |
| `dl fill` | Fill in the gaps it spotted |

There are more, but you don't need them yet. `dl --help` when you do.

---

## A day with dayLog

Every step has both a terminal and a no-terminal path. Use whichever is closer to your hands.

**9:58 AM** — Standup in two minutes. Hit **Standup** on the widget and it's on your clipboard, or run `dl standup --ai`. You wrote nothing either way.

**11:30 AM** — You merge a PR, close a ticket, sit through a meeting. dayLog picks all three up on its own. You do nothing at all.

**2:00 PM** — A 40-minute hallway conversation that changed the whole approach. No ticket, no PR, no trace. Type it into the widget's log box without leaving what you're doing — or `dl log "convinced the team to drop the queue layer" -d 40`. Five seconds, then forget about it.

**2:45 PM** — Someone asks you for something you must not drop. It goes in the widget's **Notes** tab (or `dl note "..."`), where you'll actually see it — and it never counts as logged hours.

**4:10 PM** — Starting a long block? Tap the stopwatch on the widget instead of guessing the duration later.

**6:30 PM** — A gentle nudge: *"3 hours unaccounted — what happened?"* Fill it in from the widget, or ignore it. Your call.

**Friday** — Hit **Report**. The whole week — categories, focus blocks, meeting load, tickets closed — opens in your browser. You didn't build it, you just opened it.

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
