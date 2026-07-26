# Platform support

**macOS-first.** The core CLI (logging, storage, analytics, AI summaries) is
pure Python and works anywhere. Several integrations shell out to macOS-only
tooling and degrade to "does nothing, logs why" everywhere else:

| Feature | macOS | Linux/Windows |
| --- | --- | --- |
| Core CLI (`dl log`/`day`/`week`/`standup`/etc) | ✅ | ✅ |
| Claude Code session auto-capture (hooks) | ✅ | ✅ |
| GitHub/Jira/Outlook/Confluence sync | ✅ | ✅ (all via CLI/MCP, not macOS-specific) |
| Calendar sync, `eventkit` backend | ✅ (JXA + Calendar.app) | ❌ — use `outlook` backend, or skip |
| Calendar sync, `outlook` backend | ✅ | ✅ (MCP-only, no macOS dependency) |
| Desktop widget | ✅ (Übersicht) | ❌ — no widget host today |
| Morning brief → Notes.app | ✅ | ❌ — use `delivery: email` instead |
| Full HTML report (`dl view`) | ✅ | ✅ (opens in your default browser) |
| Gap-fill reminder | ✅ (launchd) | ⚠️ manual — see `reminders/daylog-cron.md` |
| Evening checkpoint / morning-brief scheduling | ✅ (launchd) | ⚠️ manual — same cron doc, adapt the commands |

If you're on Linux, the CLI itself and every MCP/CLI-based integration
(GitHub, Jira, Outlook, Confluence, and email delivery for the morning
brief) work as-is — only the JXA/Calendar.app/Notes.app/Übersicht/launchd
pieces are macOS-specific, and each has a documented workaround above.
