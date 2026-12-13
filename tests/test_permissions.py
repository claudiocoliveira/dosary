import copy

from dosary.permissions import DEFAULT, effective, initial, settings_change_error

SETTINGS = {
    "alarm_mode": True, "ios_sound": "", "people": ["Mia"],
    "notify": ["mobile_app_a"], "medications": [{"name": "A", "min_interval_h": 0, "max_per_day": 0}],
    "reminders": [{"id": "r1", "person": "Mia", "medication": "A", "skips": {"u1": "2026-01-01 08:00"}}],
}


def changed(**kw):
    new = copy.deepcopy(SETTINGS)
    new.update(kw)
    return new


def test_admin_gets_everything():
    assert "meds" in effective({"u1": ["admin"]}, "u1", {"u1"}, set())


def test_unknown_account_gets_defaults():
    assert effective({"u1": ["admin"]}, "u9", {"u1", "u9"}, set()) == set(DEFAULT)


def test_ha_admins_are_always_admins():
    assert "admin" in effective({"u1": ["log"]}, "u1", {"u1", "u2"}, {"u1"})
    assert "admin" not in effective({"u2": ["log"]}, "u2", {"u1", "u2"}, {"u1"})


def test_initial_permissions():
    assert initial([("u1", True), ("u2", False)]) == {"u1": ["admin"], "u2": ["log", "history", "meds", "reminders", "alerts"]}


def test_settings_changes_need_the_right_permission():
    meds = changed(medications=[{"name": "B", "min_interval_h": 0, "max_per_day": 0}])
    assert settings_change_error(SETTINGS, meds, {"log"}, set()) == "forbidden"
    assert settings_change_error(SETTINGS, meds, {"meds"}, set()) is None
    assert settings_change_error(SETTINGS, changed(alarm_mode=False), {"meds", "reminders", "alerts"}, set()) == "forbidden"


def test_alert_timing_is_for_admins_only():
    timing = changed(timing={"fixed_window_h": 1, "interval_window_h": 1, "interval_tolerance_min": 10})
    assert settings_change_error(SETTINGS, timing, {"log", "history", "meds", "reminders", "alerts"}, set()) == "forbidden"
    assert settings_change_error(SETTINGS, timing, {"admin"}, set()) is None


def test_skips_alone_are_not_a_reminder_change():
    new = copy.deepcopy(SETTINGS)
    new["reminders"][0]["skips"] = {}
    assert settings_change_error(SETTINGS, new, {"log"}, set()) is None


def test_alert_destinations_only_for_own_devices():
    new = changed(notify=["mobile_app_a", "mobile_app_b"])
    assert settings_change_error(SETTINGS, new, {"alerts"}, {"mobile_app_b"}) is None
    assert settings_change_error(SETTINGS, new, {"alerts"}, {"mobile_app_a"}) == "forbidden"
    assert settings_change_error(SETTINGS, new, {"log"}, {"mobile_app_b"}) == "forbidden"


def test_generic_notify_service_is_not_a_destination():
    from dosary.logic import clean_settings

    assert clean_settings({"notify": ["notify", "send_message", "mobile_app_pixel_8"]})["notify"] == ["mobile_app_pixel_8"]
