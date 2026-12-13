import types

from homeassistant.components import persistent_notification
from homeassistant.util import dt as dt_util

from support import at
from dosary.const import EVENT_ALERT

DOSE = {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00", "dose_amount": "500", "dose_unit": "mg"}


def setup(ha, notify=("mobile_app_pixel_8", "mobile_app_iphone"), alarm=True, sound=""):
    ha.run(ha.rt.store.async_save_settings({
        "notify": list(notify), "alarm_mode": alarm, "ios_sound": sound, "people": ["Anna"],
        "reminders": [{"id": "r1", "person": "Anna", "medication": "Paracetamol", "mode": "times", "times": ["08:00"]}],
    }))


def check(ha, now):
    dt_util.set_now(at(now))
    ha.services.calls.clear()
    ha.bus.events.clear()
    ha.run(ha.rt.engine.async_check())
    return ha.services.calls


def notifications(calls):
    return [c for c in calls if c[2].get("message") != "TTS"]


def test_alert_is_sent_once_then_once_more_after_30_minutes(engine_ha):
    setup(engine_ha)
    calls = check(engine_ha, "2026-12-06 08:00")
    assert sorted(c[1] for c in notifications(calls)) == ["mobile_app_iphone", "mobile_app_pixel_8"]
    event = [e for e in engine_ha.bus.events if e[0] == EVENT_ALERT][0][1]
    assert event["kind"] == "due" and event["person"] == "Anna" and event["reminder_id"] == "r1"
    assert notifications(check(engine_ha, "2026-12-06 08:10")) == []
    calls = check(engine_ha, "2026-12-06 08:31")
    assert len(notifications(calls)) == 2
    assert [e for e in engine_ha.bus.events if e[0] == EVENT_ALERT][0][1]["kind"] == "overdue"


def test_logged_dose_stops_the_alert(engine_ha):
    setup(engine_ha)
    engine_ha.run(engine_ha.rt.store.async_add({**DOSE, "taken_at": "2026-12-06 07:30"}, "Tom"))
    assert check(engine_ha, "2026-12-06 08:00") == []


def test_phone_payload(engine_ha):
    setup(engine_ha, sound="Fanfare.wav")
    calls = check(engine_ha, "2026-12-06 08:00")
    pixel = [c for c in calls if c[1] == "mobile_app_pixel_8"]
    data = pixel[0][2]["data"]
    assert data["tag"] == "dosary-r1" and data["channel"] == "Dosary"
    assert data["push"]["sound"] == {"name": "Fanfare.wav", "critical": 1, "volume": 1.0}
    assert [a["title"] for a in data["actions"]] == ["notifications.taken_action", "notifications.skip_action"]
    assert any(c[2].get("message") == "TTS" for c in pixel)
    assert not any(c[2].get("message") == "TTS" for c in calls if c[1] == "mobile_app_iphone")


def test_without_alarm_mode_nothing_is_read_aloud(engine_ha):
    setup(engine_ha, alarm=False)
    calls = check(engine_ha, "2026-12-06 08:00")
    assert not any(c[2].get("message") == "TTS" for c in calls)
    assert calls[0][2]["data"]["push"]["interruption-level"] == "time-sensitive"


def test_other_services_get_plain_text(engine_ha):
    setup(engine_ha, notify=("sms",))
    calls = check(engine_ha, "2026-12-06 08:00")
    assert calls == [("notify", "sms", {"title": "Dosary", "message": calls[0][2]["message"]})]


def test_no_destination_uses_a_home_assistant_notification(engine_ha):
    setup(engine_ha, notify=())
    check(engine_ha, "2026-12-06 08:00")
    assert persistent_notification.created and persistent_notification.created[0]["id"] == "dosary_r1"


def test_skipped_alert_is_not_sent_to_that_account(engine_ha):
    setup(engine_ha)
    engine_ha.run(engine_ha.rt.store.async_set_skip("r1", "u1", "2026-12-06 08:00"))
    calls = check(engine_ha, "2026-12-06 08:00")
    assert [c[1] for c in notifications(calls)] == ["mobile_app_iphone"]


def test_skipped_by_everyone_sends_nothing(engine_ha):
    setup(engine_ha, notify=("mobile_app_pixel_8",))
    engine_ha.run(engine_ha.rt.store.async_set_skip("r1", "u1", "2026-12-06 08:00"))
    assert check(engine_ha, "2026-12-06 08:00") == []
    assert persistent_notification.created == []


def press(ha, action, user_id="u2"):
    event = types.SimpleNamespace(data={"action": action}, context=types.SimpleNamespace(user_id=user_id))
    ha.run(ha.rt.engine.async_handle_action(event))


def stamp(when):
    return int(at(when).timestamp())


def test_taken_button_logs_now_with_the_last_dose(engine_ha):
    setup(engine_ha)
    engine_ha.run(engine_ha.rt.store.async_add({**DOSE, "taken_at": "2026-12-05 08:00"}, "Tom"))
    dt_util.set_now(at("2026-12-06 08:05"))
    press(engine_ha, f"DOSARY_TAKEN|r1|{stamp('2026-12-06 08:00')}")
    last = engine_ha.rt.store.entries[-1]
    assert (last["taken_at"], last["dose_amount"], last["logged_by"], last["status"]) == ("2026-12-06 08:05", "500", "Anna", "taken")


def test_not_taken_button_logs_a_skipped_dose_at_the_alert_time(engine_ha):
    setup(engine_ha)
    dt_util.set_now(at("2026-12-06 08:20"))
    press(engine_ha, f"DOSARY_SKIPPED|r1|{stamp('2026-12-06 08:00')}")
    last = engine_ha.rt.store.entries[-1]
    assert (last["taken_at"], last["status"]) == ("2026-12-06 08:00", "skipped")


def test_button_after_the_dose_was_logged_only_clears(engine_ha):
    setup(engine_ha)
    engine_ha.run(engine_ha.rt.store.async_add({**DOSE, "taken_at": "2026-12-06 08:02"}, "Tom"))
    dt_util.set_now(at("2026-12-06 08:05"))
    press(engine_ha, f"DOSARY_TAKEN|r1|{stamp('2026-12-06 08:00')}")
    assert len(engine_ha.rt.store.entries) == 1


def test_unknown_or_broken_actions_are_ignored(engine_ha):
    setup(engine_ha)
    for action in ("OTHER|x", "DOSARY_TAKEN|r1", "DOSARY_TAKEN|nope|123", "DOSARY_TAKEN|r1|abc"):
        press(engine_ha, action)
    assert engine_ha.rt.store.entries == []


def test_test_buttons_answer_with_a_message(engine_ha):
    setup(engine_ha, notify=("sms",))
    engine_ha.services.calls.clear()
    press(engine_ha, "DOSARY_TEST|taken")
    assert "notifications.test_pressed" in engine_ha.services.calls[0][2]["message"]
    assert engine_ha.rt.store.entries == []


def test_logging_clears_the_notification(engine_ha):
    setup(engine_ha)
    engine_ha.services.calls.clear()
    engine_ha.run(engine_ha.rt.engine.async_clear_for("anna", "paracetamol"))
    assert {c[1] for c in engine_ha.services.calls} == {"mobile_app_pixel_8", "mobile_app_iphone"}
    assert all(c[2] == {"message": "clear_notification", "data": {"tag": "dosary-r1"}} for c in engine_ha.services.calls)
    assert persistent_notification.dismissed == ["dosary_r1"]


def test_devices_use_their_home_assistant_names(engine_ha):
    setup(engine_ha)
    assert engine_ha.rt.engine.devices_of("u1") == ["Tom's Pixel"]
    assert engine_ha.rt.engine.devices_of("u2") == ["iPhone"]


def test_moved_next_alert_is_sent_at_the_new_time(engine_ha):
    setup(engine_ha)
    settings = engine_ha.rt.store.snapshot()["settings"]
    settings["reminders"][0].update({"next_at": "2026-12-06 09:15", "next_from": "2026-12-06 07:00"})
    engine_ha.run(engine_ha.rt.store.async_save_settings(settings))
    assert notifications(check(engine_ha, "2026-12-06 08:00")) == []
    assert len(notifications(check(engine_ha, "2026-12-06 09:15"))) == 2


def test_alert_timing_from_settings(engine_ha):
    store = engine_ha.rt.store
    engine_ha.run(store.async_save_settings({
        "people": ["Anna"], "notify": ["mobile_app_pixel_8"],
        "timing": {"fixed_window_h": 2, "interval_window_h": 1, "interval_tolerance_min": 10},
        "reminders": [{"id": "r2", "person": "Anna", "medication": "Paracetamol", "mode": "interval", "interval_h": 8}],
    }))
    engine_ha.run(store.async_add({**DOSE, "taken_at": "2026-12-06 11:30"}, "Tom"))
    engine_ha.run(store.async_add({**DOSE, "taken_at": "2026-12-06 19:36"}, "Tom"))
    assert len(notifications(check(engine_ha, "2026-12-07 03:30"))) == 1
    assert notifications(check(engine_ha, "2026-12-07 04:31")) == []


def test_each_phone_gets_its_owner_language(engine_ha):
    setup(engine_ha, notify=("mobile_app_pixel_8", "mobile_app_iphone", "sms"))
    engine_ha.run(engine_ha.rt.store.async_set_language("u2", "pt", ""))
    engine_ha.rt.t = lambda lang, key, **k: f"{lang}:{key}"
    calls = {c[1]: c[2] for c in notifications(check(engine_ha, "2026-12-06 08:00"))}
    assert calls["mobile_app_iphone"]["message"] == "pt:notifications.due"
    assert calls["mobile_app_iphone"]["data"]["actions"][0]["title"] == "pt:notifications.taken_action"
    assert calls["mobile_app_pixel_8"]["message"] == "en:notifications.due"
    assert calls["sms"]["message"] == "en:notifications.due"
    event = [e for e in engine_ha.bus.events if e[0] == EVENT_ALERT][0][1]
    assert event["message"] == "en:notifications.due"
