from datetime import date

import pytest

from support import at
from dosary.const import REPEAT_AFTER_MINUTES
from dosary.logic import TIMING_DEFAULTS, clean_repeat, clean_settings, occurs_on, pending_alerts, taken_from


def rem(**kw):
    return {"id": "r", "mode": "times", "times": ["08:00"], "enabled": True, "starts_on": "2026-12-01", **kw}


def days(r, start="2026-12-01", count=70):
    d0 = date.fromisoformat(start)
    return [(d0.toordinal() + i) for i in range(count) if occurs_on(r, date.fromordinal(d0.toordinal() + i))]


def iso(ordinals):
    return [date.fromordinal(o).isoformat() for o in ordinals]


class TestOccurs:
    def test_daily_and_existing_reminders(self):
        assert all(occurs_on({"mode": "times", "times": ["08:00"]}, date(2026, 12, d)) for d in range(1, 31))
        assert not occurs_on(rem(repeat="daily"), date(2026, 11, 30))
        assert occurs_on(rem(repeat="daily"), date(2026, 12, 1))

    def test_every_n_days_from_the_start_date(self):
        assert iso(days(rem(repeat="days", every=3), count=10)) == ["2026-12-01", "2026-12-04", "2026-12-07", "2026-12-10"]

    def test_weekdays(self):
        r = rem(repeat="weekdays", every=1, weekdays=[0, 3])
        assert iso(days(r, count=14)) == ["2026-12-03", "2026-12-07", "2026-12-10", "2026-12-14"]

    def test_every_two_weeks_counts_whole_weeks_from_the_start(self):
        r = rem(repeat="weekdays", every=2, weekdays=[0], starts_on="2026-12-03")
        assert iso(days(r, count=50)) == ["2026-12-14", "2026-12-28", "2027-01-11"]

    def test_monthly_on_a_day_falls_back_to_the_last_day(self):
        r = rem(repeat="monthly", month_mode="day", month_day=31, starts_on="2026-12-01")
        assert iso(days(r, count=121)) == ["2026-12-31", "2027-01-31", "2027-02-28", "2027-03-31"]

    def test_monthly_every_two_months(self):
        r = rem(repeat="monthly", every=2, month_mode="day", month_day=15)
        assert iso(days(r, count=150)) == ["2026-12-15", "2027-02-15", "2027-04-15"]

    @pytest.mark.parametrize("nth,expected", [
        (1, ["2026-12-07", "2027-01-04", "2027-02-01"]),
        (2, ["2026-12-14", "2027-01-11", "2027-02-08"]),
        (-1, ["2026-12-28", "2027-01-25", "2027-02-22"]),
    ])
    def test_monthly_nth_weekday(self, nth, expected):
        r = rem(repeat="monthly", month_mode="nth", nth=nth, nth_weekday=0)
        assert iso(days(r, count=90)) == expected

    def test_interval_reminders_are_not_affected(self):
        assert occurs_on({"mode": "interval", "repeat": "days", "every": 9}, date(2026, 12, 2))


class TestClean:
    def test_existing_reminders_become_daily(self):
        r = clean_settings({"reminders": [{"person": "A", "medication": "M", "mode": "times", "times": ["08:00"]}]})["reminders"][0]
        assert r["repeat"] == "daily" and r["every"] == 1 and r["weekdays"] == [] and r["starts_on"] == ""

    def test_values_are_cleaned(self):
        r = clean_repeat({"repeat": "weekdays", "every": 99, "weekdays": [6, 0, 0, 9, True, "1"], "starts_on": "2026-12-01"})
        assert (r["repeat"], r["every"], r["weekdays"]) == ("weekdays", 52, [0, 6])
        assert clean_repeat({"repeat": "weekdays", "weekdays": []})["repeat"] == "daily"
        assert clean_repeat({"repeat": "monthly", "nth": 7, "month_mode": "nth", "month_day": 40, "nth_weekday": 9})["nth"] == 1
        m = clean_repeat({"repeat": "monthly", "month_day": 40, "nth_weekday": 9, "every": 0})
        assert (m["month_day"], m["nth_weekday"], m["every"]) == (31, 6, 1)
        assert clean_repeat({"repeat": "days", "starts_on": "x"})["starts_on"] == date.today().isoformat()
        assert clean_repeat({"repeat": "nope"})["repeat"] == "daily"

    def test_interval_mode_keeps_daily_repeat(self):
        r = clean_settings({"reminders": [{"person": "A", "medication": "M", "mode": "interval", "interval_h": 8, "repeat": "days", "every": 3}]})["reminders"][0]
        assert r["repeat"] == "daily"


class TestAlerts:
    def alerts(self, r, now, doses=(), **timing):
        return pending_alerts(r, [at(d) for d in doses], at(now), {**TIMING_DEFAULTS, **timing}, REPEAT_AFTER_MINUTES)

    def test_alert_only_on_scheduled_days(self):
        r = rem(repeat="weekdays", weekdays=[0])
        assert self.alerts(r, "2026-12-07 08:10") == [(at("2026-12-07 08:00"), 0)]
        assert self.alerts(r, "2026-12-08 08:10") == []

    def test_dose_a_day_early_counts_with_day_tolerance(self):
        r = rem(repeat="weekdays", weekdays=[0])
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-06 09:00"]) == []
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-05 09:00"]) == [(at("2026-12-07 08:00"), 0)]
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-05 09:00"], day_tolerance_d=2) == []

    def test_zero_day_tolerance_uses_the_hour_window(self):
        r = rem(repeat="weekdays", weekdays=[0])
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-06 09:00"], day_tolerance_d=0) == [(at("2026-12-07 08:00"), 0)]
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-07 07:00"], day_tolerance_d=0) == []

    def test_tolerance_never_reaches_the_previous_dose(self):
        r = rem(repeat="weekdays", weekdays=[0, 1])
        assert taken_from(r, at("2026-12-08 08:00"), {**TIMING_DEFAULTS, "day_tolerance_d": 3}) == at("2026-12-07 20:00")
        assert self.alerts(r, "2026-12-08 08:10", ["2026-12-07 08:05"], day_tolerance_d=3) == [(at("2026-12-08 08:00"), 0)]

    def test_daily_reminders_keep_the_hour_window(self):
        r = rem(repeat="daily", times=["08:00"])
        assert self.alerts(r, "2026-12-07 08:10", ["2026-12-06 20:00"]) == [(at("2026-12-07 08:00"), 0)]

    def test_monthly_nth_alert(self):
        r = rem(repeat="monthly", month_mode="nth", nth=1, nth_weekday=0, times=["09:00"])
        assert self.alerts(r, "2027-01-04 09:05") == [(at("2027-01-04 09:00"), 0)]
        assert self.alerts(r, "2027-01-11 09:05") == []
