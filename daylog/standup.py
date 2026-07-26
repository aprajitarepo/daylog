"""Template-based standup generation: group yesterday/today entries by jira then category."""

from __future__ import annotations

from datetime import date, timedelta

from daylog.models import Entry


def last_workday(day: date) -> date:
    """The most recent day someone would actually have logged work for, as of
    `day`. On a Monday, "yesterday" is Friday, not Sunday -- weekends aren't
    workdays, so a plain `day - 1` walks a Monday standup/morning-brief into
    an empty Sunday log instead of the work that actually happened before
    the weekend. Same reasoning applies on Sunday itself: `day - 1` lands on
    Saturday, still not a workday, so that also resolves back to Friday."""
    if day.weekday() == 0:  # Monday
        return day - timedelta(days=3)
    if day.weekday() == 6:  # Sunday
        return day - timedelta(days=2)
    return day - timedelta(days=1)


def previous_period_dates(today: date) -> list[date]:
    """Every date in the "previous" bucket before `today`, oldest first --
    just `last_workday(today)` on a normal weekday, but Friday through
    Sunday when `today` is Sat/Sun/Mon, so a weekend's worth of logged work
    (or a Monday standup) doesn't silently drop Saturday/Sunday entries just
    because they aren't workdays."""
    start = last_workday(today)
    return [start + timedelta(days=i) for i in range((today - start).days)]


def _fmt_duration(minutes: int) -> str:
    if minutes >= 60:
        h, m = divmod(minutes, 60)
        return f"{h}h{m}m" if m else f"{h}h"
    return f"{minutes}m"


def _group_lines(entries: list[Entry]) -> list[str]:
    by_jira: dict[str, list[Entry]] = {}
    others: list[Entry] = []
    for e in entries:
        if e.jira:
            by_jira.setdefault(e.jira, []).append(e)
        else:
            others.append(e)

    lines = []
    for jira, group in sorted(by_jira.items()):
        total = sum(e.duration_min for e in group)
        titles = "; ".join(dict.fromkeys(e.title for e in group))
        lines.append(f"- {titles} ({jira}, {_fmt_duration(total)})")

    by_category: dict[str, list[Entry]] = {}
    for e in others:
        by_category.setdefault(e.category, []).append(e)

    for category, group in by_category.items():
        if category == "review" and len(group) > 1:
            lines.append(f"- Reviewed {len(group)} PRs")
            continue
        for e in group:
            lines.append(f"- {e.title} ({_fmt_duration(e.duration_min)})")

    return lines


def build_standup(prev_entries: list[Entry], today_entries: list[Entry], prev_label: str = "Yesterday") -> str:
    parts = [f"{prev_label}:"]
    p_lines = _group_lines(prev_entries)
    parts.extend(p_lines if p_lines else ["- (nothing logged)"])
    parts.append("")
    parts.append("Today:")
    t_lines = _group_lines(today_entries)
    parts.extend(t_lines if t_lines else ["- (nothing logged yet)"])
    return "\n".join(parts)
