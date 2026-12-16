import pytest

from support import TZ, at
from dosary.const import REPEAT_AFTER_MINUTES
from dosary.logic import (
    InvalidInput,
    clean_dose,
    clean_entry,
    clean_reminder_request,
    clean_settings,
    doses_for,
    ensure_names,
    follow_edited_dose,
    TIMING_DEFAULTS,
    clean_timing,
    interval_anchor,
    pending_alerts,
    reminder_from_dose,
)

ENTRY = {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"}


class TestEntries:
    def test_valid_entry_is_normalised(self):
        e = clean_entry({**ENTRY, "dose_amount": "2,50", "dose_unit": "ml", "notes": "  fever   38  "})
        assert e == {"taken_at": "2026-12-06 10:00", "person": "Anna", "medication": "Paracetamol",
                     "dose_amount": "2.5", "dose_unit": "ml", "status": "taken", "notes": "fever 38"}

    @pytest.mark.parametrize("change,key", [
        ({"person": " "}, "missing_person"),
        ({"medication": ""}, "missing_medication"),
        ({"taken_at": "06/12/2026 10:00"}, "bad_datetime"),
        ({"status": "lost"}, "bad_request"),
        ({"dose_amount": "abc", "dose_unit": "mg"}, "bad_dose"),
        ({"dose_amount": "5", "dose_unit": "spoons"}, "bad_dose"),
        ({"dose_amount": "-1", "dose_unit": "mg"}, "bad_dose"),
    ])
    def test_invalid_entries(self, change, key):
        with pytest.raises(InvalidInput) as err:
            clean_entry({**ENTRY, **change})
        assert err.value.key == key

    def test_not_a_dict(self):
        with pytest.raises(InvalidInput):
            clean_entry(None)

    def test_skipped_dose_has_no_amount(self):
        e = clean_entry({**ENTRY, "status": "skipped", "dose_amount": "5", "dose_unit": "mg"})
        assert (e["dose_amount"], e["dose_unit"]) == ("", "")

    def test_long_names_and_notes_are_cut(self):
        e = clean_entry({**ENTRY, "person": "A" * 200, "notes": "x" * 500})
        assert len(e["person"]) == 80 and len(e["notes"]) == 200

    def test_dose_is_optional(self):
        assert clean_dose("", "mg") == ("", "")
        assert clean_dose("0.250", "mg") == ("0.25", "mg")

    @pytest.mark.parametrize("unit", ["suppositories", "patches", "ampoules", "sprays"])
    def test_new_dose_forms_are_accepted(self, unit):
        assert clean_dose("1", unit) == ("1", unit)
        e = clean_entry({**ENTRY, "dose_amount": "2", "dose_unit": unit})
        assert (e["dose_amount"], e["dose_unit"]) == ("2", unit)

    def test_page_and_server_list_the_same_units(self):
        import re
        from pathlib import Path
        from dosary.logic import DOSE_UNITS
        js = (Path(__file__).parents[1] / "custom_components/dosary/www/dosary-panel.js").read_text(encoding="utf-8")
        page = re.search(r"const UNITS = \[([^\]]+)\]", js).group(1).replace('"', "").replace(" ", "").split(",")
        assert page == list(DOSE_UNITS)


class TestSettings:
    def test_defaults(self):
        s = clean_settings(None)
        assert "language" not in s and s["alarm_mode"] is True and s["people"] == [] and s["user_languages"] == {}

    def test_cleaning(self):
        s = clean_settings({
            "language": "xx", "ios_sound": "../../etc", "notify": ["sms", "Bad Name", "notify", "sms"],
            "people": ["mia", "Anna", "MIA", ""],
            "medications": ["Zinc", {"name": "aspirin", "min_interval_h": 999, "max_per_day": 3}, {"name": "ZINC"}],
        })
        assert "language" not in s
        assert s["ios_sound"] == ""
        assert s["notify"] == ["sms"]
        assert s["people"] == ["Anna", "mia"]
        assert [m["name"] for m in s["medications"]] == ["aspirin", "Zinc"]
        assert s["medications"][0]["min_interval_h"] == 0 and s["medications"][0]["max_per_day"] == 3

    def test_reminders_are_validated(self):
        s = clean_settings({"reminders": [
            {"person": "Mia", "medication": "A", "mode": "times", "times": ["08:00", "25:00", "08:00", "20:30"]},
            {"person": "Mia", "medication": "A", "mode": "interval", "interval_h": 0},
            {"person": "Mia", "medication": "A", "mode": "weekly"},
            {"person": "", "medication": "A", "mode": "interval", "interval_h": 8},
            {"id": "bad id!", "person": "Mia", "medication": "B", "mode": "interval", "interval_h": 8,
             "until": "never", "ends_at": "2026-12-10 08:00", "skips": {"u1": "2026-12-06 08:00", "u2": "soon"}},
        ]})
        times, interval = s["reminders"]
        assert times["times"] == ["08:00", "20:30"] and times["interval_h"] == 0
        assert interval["until"] == "" and interval["ends_at"] == "2026-12-10 08:00"
        assert interval["skips"] == {"u1": "2026-12-06 08:00"}
        assert len(interval["id"]) == 12

    def test_ensure_names_adds_new_people_and_medications(self):
        s = clean_settings({"people": ["Anna"], "medications": ["A"]})
        assert ensure_names(s, "anna", "a") is False
        assert ensure_names(s, "Mia", "B") is True
        assert s["people"] == ["Anna", "Mia"] and [m["name"] for m in s["medications"]] == ["A", "B"]


class TestFixedTimes:
    REMINDER = {"id": "r", "mode": "times", "times": ["08:00", "20:00"], "enabled": True}

    def alerts(self, now, doses=(), timing=None, **kw):
        return pending_alerts({**self.REMINDER, **kw}, [at(d) for d in doses], at(now), {**TIMING_DEFAULTS, **(timing or {})}, REPEAT_AFTER_MINUTES)

    def test_due_at_the_time(self):
        assert self.alerts("2026-12-06 08:00") == [(at("2026-12-06 08:00"), 0)]

    def test_not_before_the_time(self):
        assert self.alerts("2026-12-06 07:59") == []

    def test_second_alert_after_30_minutes(self):
        assert self.alerts("2026-12-06 08:30") == [(at("2026-12-06 08:00"), 1)]

    def test_window_closes_after_2_hours(self):
        assert self.alerts("2026-12-06 09:59") == [(at("2026-12-06 08:00"), 1)]
        assert self.alerts("2026-12-06 10:00") == []

    def test_dose_after_the_time_closes_the_alert(self):
        assert self.alerts("2026-12-06 08:40", ["2026-12-06 08:30"]) == []
        assert self.alerts("2026-12-06 09:00", ["2026-12-06 08:30"], times=["08:00", "20:00"]) == []
        assert self.alerts("2026-12-06 20:00", ["2026-12-06 08:30"], times=["08:00", "20:00"]) == [(at("2026-12-06 20:00"), 0)]

    def test_dose_in_the_2_hours_before_counts(self):
        assert self.alerts("2026-12-06 08:10", ["2026-12-06 06:30"]) == []
        assert self.alerts("2026-12-06 08:10", ["2026-12-06 05:30"]) == [(at("2026-12-06 08:00"), 0)]

    def test_end_time_on_fixed_times(self):
        assert self.alerts("2026-12-06 20:00", ends_at="2026-12-06 20:00", times=["08:00", "20:00"]) == [(at("2026-12-06 20:00"), 0)]
        assert self.alerts("2026-12-06 20:00", ends_at="2026-12-06 19:59", times=["08:00", "20:00"]) == []

    def test_window_can_be_changed(self):
        one = {"fixed_window_h": 1}
        assert self.alerts("2026-12-06 08:59", timing=one) == [(at("2026-12-06 08:00"), 1)]
        assert self.alerts("2026-12-06 09:00", timing=one) == []
        assert self.alerts("2026-12-06 08:10", ["2026-12-06 06:30"], timing=one) == [(at("2026-12-06 08:00"), 0)]
        assert self.alerts("2026-12-06 08:10", ["2026-12-06 07:00"], timing=one) == []
        assert self.alerts("2026-12-06 11:59", timing={"fixed_window_h": 4}) == [(at("2026-12-06 08:00"), 1)]

    def test_yesterday_evening_still_alerts_after_midnight(self):
        assert self.alerts("2026-12-07 00:30", times=["23:00"]) == [(at("2026-12-06 23:00"), 1)]

    def test_disabled_and_ended(self):
        assert self.alerts("2026-12-06 08:00", enabled=False) == []
        assert self.alerts("2026-12-06 08:00", until="2026-12-05") == []
        assert self.alerts("2026-12-06 08:00", until="2026-12-06") != []


class TestInterval:
    REMINDER = {"id": "r", "mode": "interval", "interval_h": 8, "enabled": True}

    def alerts(self, now, doses, timing=None, **kw):
        return pending_alerts({**self.REMINDER, **kw}, [at(d) for d in doses], at(now), {**TIMING_DEFAULTS, **(timing or {})}, REPEAT_AFTER_MINUTES)

    def test_counts_from_the_last_dose(self):
        assert self.alerts("2026-12-06 18:00", ["2026-12-06 02:00", "2026-12-06 10:00"]) == [(at("2026-12-06 18:00"), 0)]

    def test_no_dose_no_alert(self):
        assert self.alerts("2026-12-06 18:00", []) == []

    def test_future_doses_are_ignored(self):
        assert self.alerts("2026-12-06 18:00", ["2026-12-06 10:00", "2026-12-06 20:00"]) == [(at("2026-12-06 18:00"), 0)]

    def test_missed_slots_move_on(self):
        assert self.alerts("2026-12-07 10:30", ["2026-12-06 10:00"]) == [(at("2026-12-07 10:00"), 1)]

    def test_long_gap_lands_on_the_schedule(self):
        assert self.alerts("2027-12-06 10:00", ["2026-12-06 10:00"]) == [(at("2027-12-06 10:00"), 0)]

    def test_short_interval_alerts_the_oldest_open_slot(self):
        assert self.alerts("2026-12-06 13:00", ["2026-12-06 09:00"], interval_h=0.5) == [(at("2026-12-06 12:30"), 1)]

    def test_alert_stays_on_for_1_hour_by_default(self):
        assert self.alerts("2026-12-06 18:59", ["2026-12-06 10:00"]) == [(at("2026-12-06 18:00"), 1)]
        assert self.alerts("2026-12-06 19:00", ["2026-12-06 10:00"]) == []
        assert self.alerts("2026-12-06 20:30", ["2026-12-06 10:00"], timing={"interval_window_h": 3}) == [(at("2026-12-06 18:00"), 1)]

    def test_without_tolerance_counts_from_the_exact_dose(self):
        doses = ["2026-12-06 11:30", "2026-12-06 19:36"]
        assert self.alerts("2026-12-07 03:30", doses) == []
        assert self.alerts("2026-12-07 03:36", doses) == [(at("2026-12-07 03:36"), 0)]

    def test_dose_within_tolerance_keeps_the_schedule(self):
        tol = {"interval_tolerance_min": 10}
        assert self.alerts("2026-12-07 03:30", ["2026-12-06 11:30", "2026-12-06 19:36"], timing=tol) == [(at("2026-12-07 03:30"), 0)]
        assert self.alerts("2026-12-07 03:30", ["2026-12-06 11:30", "2026-12-06 19:25"], timing=tol) == [(at("2026-12-07 03:30"), 0)]
        assert self.alerts("2026-12-07 03:30", ["2026-12-06 11:30", "2026-12-06 19:40"], timing=tol) == [(at("2026-12-07 03:30"), 0)]

    def test_dose_beyond_tolerance_moves_the_schedule(self):
        tol = {"interval_tolerance_min": 10}
        doses = ["2026-12-06 11:30", "2026-12-06 19:50"]
        assert self.alerts("2026-12-07 03:30", doses, timing=tol) == []
        assert self.alerts("2026-12-07 03:50", doses, timing=tol) == [(at("2026-12-07 03:50"), 0)]

    def test_small_delays_do_not_add_up(self):
        tol = {"interval_tolerance_min": 10}
        doses = ["2026-12-06 03:30", "2026-12-06 11:38", "2026-12-06 19:38"]
        assert self.alerts("2026-12-07 03:30", doses, timing=tol) == [(at("2026-12-07 03:30"), 0)]

    def test_dose_at_the_end_time_is_the_last_one(self):
        assert self.alerts("2026-12-06 18:00", ["2026-12-06 10:00"], ends_at="2026-12-06 18:00") == [(at("2026-12-06 18:00"), 0)]
        assert self.alerts("2026-12-06 18:00", ["2026-12-06 10:00"], ends_at="2026-12-06 17:59") == []
        assert self.alerts("2026-12-07 02:00", ["2026-12-06 10:00", "2026-12-06 18:00"], ends_at="2026-12-06 18:00") == []


class TestDoses:
    def test_doses_for_filters_person_medication_and_status(self):
        entries = [
            {**ENTRY, "taken_at": "2026-12-06 12:00"},
            {**ENTRY, "taken_at": "2026-12-06 08:00", "status": "skipped"},
            {**ENTRY, "person": "Mia"},
            {**ENTRY, "taken_at": "bad"},
        ]
        assert doses_for(entries, "anna", "paracetamol", TZ) == [at("2026-12-06 12:00")]
        assert doses_for(entries, "Anna", "Paracetamol", TZ, include_skipped=True) == [at("2026-12-06 08:00"), at("2026-12-06 12:00")]


class TestReminderFromDose:
    def test_request(self):
        assert clean_reminder_request(None) is None
        assert clean_reminder_request({"interval_h": "8", "days": 3}) == (8, 3)
        for bad in ({"interval_h": 0, "days": 3}, {"interval_h": 8}, "x"):
            with pytest.raises(InvalidInput):
                clean_reminder_request(bad)

    def test_reminder_ends_after_the_days(self):
        r = reminder_from_dose({**ENTRY, "id": "e1"}, 8, 3)
        assert r["ends_at"] == "2026-12-09 02:00" and r["from_entry"] == "e1" and r["interval_h"] == 8
        assert reminder_from_dose({**ENTRY, "id": "e1"}, 12, 1)["ends_at"] == "2026-12-06 22:00"
        assert reminder_from_dose({**ENTRY, "id": "e1"}, 5, 1)["ends_at"] == "2026-12-07 06:00"

    def test_edited_dose_moves_its_reminder(self):
        r = reminder_from_dose({**ENTRY, "id": "e1"}, 8, 3)
        other = {**reminder_from_dose({**ENTRY, "id": "e2"}, 8, 3)}
        new = {**ENTRY, "id": "e1", "taken_at": "2026-12-06 11:30", "person": "Mia"}
        assert follow_edited_dose([r, other], {**ENTRY, "id": "e1"}, new) == 1
        assert r["ends_at"] == "2026-12-09 03:30" and r["person"] == "Mia"
        assert other["ends_at"] == "2026-12-09 02:00"

    def test_old_reminders_without_link_match_by_whole_days(self):
        legacy = {"mode": "interval", "person": "Anna", "medication": "Paracetamol", "ends_at": "2026-12-09 10:00", "from_entry": ""}
        odd = {**legacy, "ends_at": "2026-12-09 11:00"}
        follow_edited_dose([legacy, odd], {**ENTRY, "id": "e1"}, {**ENTRY, "taken_at": "2026-12-06 09:00"})
        assert legacy["ends_at"] == "2026-12-09 09:00" and legacy["from_entry"] == "e1"
        assert odd["ends_at"] == "2026-12-09 11:00"


class TestNextAlertOverride:
    TIMES = {"id": "r", "mode": "times", "times": ["08:00", "20:00"], "enabled": True}
    INTERVAL = {"id": "r", "mode": "interval", "interval_h": 8, "enabled": True}

    def alerts(self, reminder, now, doses=(), **kw):
        return pending_alerts({**reminder, **kw}, [at(d) for d in doses], at(now), TIMING_DEFAULTS, REPEAT_AFTER_MINUTES)

    def test_moved_time_replaces_the_next_fixed_time(self):
        moved = {"next_at": "2026-12-06 21:30", "next_from": "2026-12-06 15:00"}
        assert self.alerts(self.TIMES, "2026-12-06 20:10", **moved) == []
        assert self.alerts(self.TIMES, "2026-12-06 21:30", **moved) == [(at("2026-12-06 21:30"), 0)]
        assert self.alerts(self.TIMES, "2026-12-06 22:05", **moved) == [(at("2026-12-06 21:30"), 1)]
        assert self.alerts(self.TIMES, "2026-12-07 08:00", **moved) == [(at("2026-12-07 08:00"), 0)]

    def test_moved_time_for_an_interval_reminder(self):
        moved = {"next_at": "2026-12-06 19:30", "next_from": "2026-12-06 12:00"}
        doses = ["2026-12-06 10:00"]
        assert self.alerts(self.INTERVAL, "2026-12-06 18:05", doses, **moved) == []
        assert self.alerts(self.INTERVAL, "2026-12-06 19:30", doses, **moved) == [(at("2026-12-06 19:30"), 0)]
        assert self.alerts(self.INTERVAL, "2026-12-07 02:00", doses, **moved) == []
        assert self.alerts(self.INTERVAL, "2026-12-07 03:30", doses, **moved) == [(at("2026-12-07 03:30"), 0)]
        assert self.alerts(self.INTERVAL, "2026-12-07 11:30", doses, **moved) == [(at("2026-12-07 11:30"), 0)]

    def test_a_dose_after_the_change_returns_to_the_normal_schedule(self):
        moved = {"next_at": "2026-12-06 19:30", "next_from": "2026-12-06 12:00"}
        doses = ["2026-12-06 10:00", "2026-12-06 13:00"]
        assert self.alerts(self.INTERVAL, "2026-12-06 19:30", doses, **moved) == []
        assert self.alerts(self.INTERVAL, "2026-12-06 21:00", doses, **moved) == [(at("2026-12-06 21:00"), 0)]

    def test_moved_time_is_kept_when_cleaned(self):
        s = clean_settings({"reminders": [
            {**self.TIMES, "person": "Mia", "medication": "A", "next_at": "2026-12-06 21:30", "next_from": "2026-12-06 15:00"},
            {**self.TIMES, "person": "Mia", "medication": "B", "next_at": "tonight", "next_from": "2026-12-06 15:00"},
        ]})
        assert (s["reminders"][0]["next_at"], s["reminders"][0]["next_from"]) == ("2026-12-06 21:30", "2026-12-06 15:00")
        assert (s["reminders"][1]["next_at"], s["reminders"][1]["next_from"]) == ("", "")

    def test_disabled_reminder_ignores_the_moved_time(self):
        moved = {"next_at": "2026-12-06 21:30", "next_from": "2026-12-06 15:00", "enabled": False}
        assert self.alerts(self.TIMES, "2026-12-06 21:30", **moved) == []


class TestTiming:
    def test_defaults(self):
        assert clean_timing(None) == {"fixed_window_h": 2, "interval_window_h": 1, "interval_tolerance_min": 0, "day_tolerance_d": 1}
        assert clean_settings({})["timing"] == clean_timing(None)

    def test_values_are_kept_within_limits(self):
        assert clean_timing({"fixed_window_h": "1,5", "interval_window_h": 0.1, "interval_tolerance_min": 500, "day_tolerance_d": 30}) == {
            "fixed_window_h": 1.5, "interval_window_h": 0.5, "interval_tolerance_min": 60, "day_tolerance_d": 7}
        assert clean_timing({"fixed_window_h": "x", "interval_window_h": float("nan"), "interval_tolerance_min": "10.4", "day_tolerance_d": "2,6"}) == {
            "fixed_window_h": 2, "interval_window_h": 1, "interval_tolerance_min": 10, "day_tolerance_d": 3}

    def test_anchor(self):
        from datetime import timedelta
        step, tol = timedelta(hours=8), timedelta(minutes=10)
        assert interval_anchor([], step, tol) is None
        assert interval_anchor([at("2026-12-06 11:30"), at("2026-12-06 19:39")], step, tol) == at("2026-12-06 19:30")
        assert interval_anchor([at("2026-12-06 11:30"), at("2026-12-06 19:39")], step, timedelta(0)) == at("2026-12-06 19:39")


class TestUserLanguages:
    def test_cleaning(self):
        assert clean_settings({"user_languages": {
            "u1": {"choice": "pt", "detected": "en"},
            "u2": {"choice": "xx", "detected": "zz"},
            "": {"choice": "pt"},
            "u3": "pt",
        }})["user_languages"] == {"u1": {"choice": "pt", "detected": "en"}, "u2": {"choice": "auto", "detected": ""}}



class TestEndOfDay:
    def test_date_only_end_becomes_the_end_of_that_day(self):
        s = clean_settings({"people": ["Anna"], "reminders": [
            {"person": "Anna", "medication": "Paracetamol", "mode": "interval", "interval_h": 8, "until": "2026-12-06"},
            {"person": "Anna", "medication": "Paracetamol", "mode": "times", "times": ["08:00"], "until": "2026-12-06", "ends_at": "2026-12-06 10:00"},
        ]})
        first, second = s["reminders"]
        assert (first["until"], first["ends_at"]) == ("", "2026-12-06 23:59")
        assert (second["until"], second["ends_at"]) == ("", "2026-12-06 10:00")

    def test_interval_stops_at_the_end_of_the_day(self):
        r = {"enabled": True, "mode": "interval", "interval_h": 8, "times": [], "until": "", "ends_at": "2026-12-06 23:59"}
        run = lambda now: pending_alerts(r, [at("2026-12-06 10:00")], at(now), TIMING_DEFAULTS, REPEAT_AFTER_MINUTES)
        assert run("2026-12-06 18:00") == [(at("2026-12-06 18:00"), 0)]
        assert run("2026-12-07 02:00") == []

    def test_last_minute_of_the_day_counts(self):
        r = {"enabled": True, "mode": "times", "interval_h": 0, "times": ["23:59"], "until": "", "ends_at": "2026-12-06 23:59"}
        run = lambda now: pending_alerts(r, [], at(now), TIMING_DEFAULTS, REPEAT_AFTER_MINUTES)
        assert run("2026-12-06 23:59") == [(at("2026-12-06 23:59"), 0)]
        assert run("2026-12-07 23:59") == []
