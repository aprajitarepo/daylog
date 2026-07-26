import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import date

from daylog.standup import last_workday, previous_period_dates


def test_last_workday_monday_is_friday():
    monday = date(2026, 7, 27)
    assert last_workday(monday) == date(2026, 7, 24)


def test_last_workday_other_days_is_prior_day():
    tuesday = date(2026, 7, 28)
    assert last_workday(tuesday) == date(2026, 7, 27)

    saturday = date(2026, 7, 25)
    assert last_workday(saturday) == date(2026, 7, 24)


def test_last_workday_sunday_is_friday():
    sunday = date(2026, 7, 26)
    assert last_workday(sunday) == date(2026, 7, 24)


def test_previous_period_dates_weekday_is_just_yesterday():
    tuesday = date(2026, 7, 28)
    assert previous_period_dates(tuesday) == [date(2026, 7, 27)]


def test_previous_period_dates_saturday_is_friday_only():
    saturday = date(2026, 7, 25)
    assert previous_period_dates(saturday) == [date(2026, 7, 24)]


def test_previous_period_dates_sunday_is_friday_and_saturday():
    sunday = date(2026, 7, 26)
    assert previous_period_dates(sunday) == [date(2026, 7, 24), date(2026, 7, 25)]


def test_previous_period_dates_monday_is_friday_through_sunday():
    monday = date(2026, 7, 27)
    assert previous_period_dates(monday) == [date(2026, 7, 24), date(2026, 7, 25), date(2026, 7, 26)]
