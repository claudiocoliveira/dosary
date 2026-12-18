"""Security and robustness tests: who may do what, hostile input, and data safety."""
import asyncio
import copy
import csv
import os
from datetime import datetime, timedelta

import pytest

from dosary.alerts import ACTION_TAKEN
from dosary.logic import MAX_NAME, MAX_NOTES

DOSE = {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"}
GARBAGE = [None, [], "text", 0, 1.5, True, {"a": {"b": [1, 2]}}, {"person": ["x"], "medication": {"y": 1}, "taken_at": 5},
           {"person": "A" * 10_000, "medication": "B" * 10_000, "taken_at": "9999-99-99 99:99"}, ValueError("not json")]


def _set(ha, users, perms):
    assert ha.call(ha_views().PermissionsView, "put", users["Tom"], {"permissions": {"u3": perms}})[0] == 200


def ha_views():
    from dosary import api
    return api


def _seed(ha, users, views):
    tom = users["Tom"]
    _, body = ha.call(views.EntriesView, "post", tom, {**DOSE, "reminder": {"interval_h": 8, "days": 3}})
    return body


def _settings(ha):
    return copy.deepcopy(ha.rt.store.snapshot()["settings"])


# --- who may do what -------------------------------------------------------------------------

MATRIX = {
    #                 add dose  edit other  add med  add reminder  rename med  test alert  skip  timing  people
    "none":          (403,      403,        403,     403,          403,        403,        403,  403,    403),
    "log":           (200,      403,        403,     403,          403,        403,        403,  403,    403),
    "history":       (403,      200,        403,     403,          403,        403,        403,  403,    403),
    "meds":          (403,      403,        200,     403,          200,        403,        403,  403,    403),
    "reminders":     (403,      403,        403,     200,          403,        403,        403,  403,    403),
    "alerts":        (403,      403,        403,     403,          403,        200,        200,  403,    403),
}


@pytest.mark.parametrize("perm", list(MATRIX))
def test_each_permission_allows_only_its_own_actions(ha, users, views, perm):
    body = _seed(ha, users, views)
    rid = body["settings"]["reminders"][0]["id"]
    other = body["entries"][0]["id"]
    s = body["settings"]
    s["notify"] = ["mobile_app_iphone"]
    ha.call(views.SettingsView, "put", users["Tom"], s)
    _set(ha, users, [] if perm == "none" else [perm])
    mia = users["Mia"]
    expected = MATRIX[perm]

    got = [ha.call(views.EntriesView, "post", mia, {**DOSE, "taken_at": "2026-12-06 11:00"})[0],
           ha.call(views.EntryView, "put", mia, {**DOSE, "taken_at": "2026-12-06 10:30"}, other)[0]]
    s = _settings(ha)
    s["medications"].append({"name": "New med", "min_interval_h": 0, "max_per_day": 0})
    got.append(ha.call(views.SettingsView, "put", mia, s)[0])
    s = _settings(ha)
    s["reminders"].append({"person": "Anna", "medication": "Paracetamol", "mode": "times", "times": ["09:00"]})
    got.append(ha.call(views.SettingsView, "put", mia, s)[0])
    got.append(ha.call(views.RenameMedicationView, "post", mia, {"from": "Paracetamol", "to": "Paracetamol 500"})[0])
    got.append(ha.call(views.TestView, "post", mia)[0])
    status = ha.call(views.SkipView, "post", mia, {"at": "2026-12-06 18:00"}, rid)[0]
    got.append(200 if status in (200, 400) and perm == "alerts" else status)
    s = _settings(ha)
    s["timing"] = {**s["timing"], "fixed_window_h": 3}
    got.append(ha.call(views.SettingsView, "put", mia, s)[0])
    s = _settings(ha)
    s["people"] = [*s["people"], "Intruder"]
    got.append(ha.call(views.SettingsView, "put", mia, s)[0])
    assert tuple(got) == expected
    assert ha.call(views.PermissionsView, "put", mia, {"permissions": {"u3": ["admin"]}})[0] == 403


def test_account_without_permissions_sees_no_data(ha, users, views):
    _seed(ha, users, views)
    _set(ha, users, [])
    status, body = ha.call(views.DataView, "get", users["Mia"])
    assert status == 200
    assert body["entries"] == [] and body["settings"] == {} and body["profiles"] == [] and body["targets"] == {}
    assert body["me"]["perms"] == [] and "users" not in body
    _, admin = ha.call(views.DataView, "get", users["Tom"])
    assert admin["entries"] and admin["settings"]["people"]


def test_settings_body_cannot_grant_permissions_links_or_languages(ha, users, views):
    _set(ha, users, ["meds", "reminders", "alerts"])
    before = copy.deepcopy(ha.rt.store.settings)
    s = _settings(ha)
    s["permissions"] = {"u3": ["admin"]}
    s["person_info"] = {"Anna": {"user_id": "u3", "avatar": ""}}
    s["user_languages"] = {"u1": {"choice": "de", "detected": "de"}}
    s["medications"].append({"name": "Allowed change", "min_interval_h": 0, "max_per_day": 0})
    assert ha.call(views.SettingsView, "put", users["Mia"], s)[0] == 200
    after = ha.rt.store.settings
    assert after["permissions"] == before["permissions"]
    assert after["person_info"] == before["person_info"]
    assert after["user_languages"] == before["user_languages"]
    assert "admin" not in ha.run(ha.rt.async_perms(users["Mia"]))


def test_only_admins_link_accounts_or_merge(ha, users, views):
    s = _settings(ha)
    s["people"] = ["Anna", "Mia"]
    ha.call(views.SettingsView, "put", users["Tom"], s)
    _set(ha, users, ["log", "history", "meds", "reminders", "alerts"])
    mia = users["Mia"]
    assert ha.call(views.PersonView, "post", mia, {"name": "Anna", "user_id": "u3"})[0] == 403
    assert ha.call(views.PersonView, "post", mia, {"name": "Anna", "new_name": "Mia", "merge": True})[0] == 403
    assert ha.call(views.PersonView, "post", mia, {"name": "Anna", "new_name": "Annie"})[0] == 403
    assert ha.rt.store.settings["people"] == ["Anna", "Mia"]


def test_language_changes_only_the_callers_own_account(ha, users, views):
    assert ha.call(views.LanguageView, "put", users["Mia"], {"language": "de", "detected": "pt", "user_id": "u1"})[0] == 200
    langs = ha.rt.store.settings["user_languages"]
    assert langs.get("u3", {}).get("choice") == "de" and "u1" not in langs


def test_skip_is_only_for_the_callers_own_devices(ha, users, views):
    body = _seed(ha, users, views)
    rid = body["settings"]["reminders"][0]["id"]
    s = body["settings"]
    s["notify"] = ["mobile_app_pixel_8"]
    ha.call(views.SettingsView, "put", users["Tom"], s)
    assert ha.call(views.SkipView, "post", users["Anna"], {"at": "2026-12-06 18:00"}, rid)[0] == 400
    assert ha.rt.store.settings["reminders"][0]["skips"] == {}


# --- hostile input -------------------------------------------------------------------------


def _calls(views, rid, eid):
    return [
        (views.EntriesView, "post", ()), (views.EntryView, "put", (eid,)), (views.SettingsView, "put", ()),
        (views.LanguageView, "put", ()), (views.SkipView, "post", (rid,)), (views.RenameMedicationView, "post", ()),
        (views.PersonView, "post", ()), (views.PermissionsView, "put", ()),
    ]


@pytest.mark.parametrize("garbage", GARBAGE, ids=[type(g).__name__ + str(i) for i, g in enumerate(GARBAGE)])
def test_garbage_bodies_never_crash_or_damage_the_files(ha, users, views, garbage):
    body = _seed(ha, users, views)
    rid, eid = body["settings"]["reminders"][0]["id"], body["entries"][0]["id"]
    for view, method, args in _calls(views, rid, eid):
        status, _ = ha.call(view, method, users["Tom"], garbage, *args)
        assert status < 500, (view.__name__, method, garbage)
    from dosary.store import DoseStore
    fresh = DoseStore(ha.hass)
    fresh._load()
    assert not fresh.problems
    assert any(u for u in ha.rt.store.settings["permissions"].values() if "admin" in u)


def test_long_text_is_cut_to_its_limit(ha, users, views):
    status, body = ha.call(views.EntriesView, "post", users["Tom"],
                           {**DOSE, "person": "P" * 5000, "medication": "M" * 5000, "notes": "N " * 5000})
    assert status == 200
    e = body["entries"][-1]
    assert len(e["person"]) == MAX_NAME and len(e["medication"]) == MAX_NAME and len(e["notes"]) <= MAX_NOTES


@pytest.mark.parametrize("avatar", ["javascript:alert(1)", "https://evil.example/x.png", "data:text/html;base64,PHNjcmlwdD4=",
                                    "data:image/svg+xml;base64,PHN2Zz4=", "data:image/jpeg;base64," + "A" * 3_000_000])
def test_unsafe_or_huge_photos_are_refused(ha, users, views, avatar):
    s = _settings(ha)
    s["people"] = ["Anna"]
    ha.call(views.SettingsView, "put", users["Tom"], s)
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "avatar": avatar})
    assert ha.rt.store.settings.get("person_info", {}).get("Anna", {}).get("avatar", "") == ""


@pytest.mark.parametrize("bad_id", ["../../settings", "..%2F..%2Fsettings", "/etc/passwd", "a" * 500, "", "x;rm -rf"])
def test_ids_from_the_url_never_touch_other_files(ha, users, views, tmp_path, bad_id):
    _seed(ha, users, views)
    before = sorted(os.listdir(tmp_path))
    tom = users["Tom"]
    assert ha.call(views.EntryView, "put", tom, DOSE, bad_id)[0] in (400, 404)
    assert ha.call(views.EntryView, "delete", tom, None, bad_id)[0] in (400, 404)
    assert ha.call(views.SkipView, "post", tom, {"at": "2026-12-06 18:00"}, bad_id)[0] in (400, 404)
    assert sorted(os.listdir(tmp_path)) == before


FORMULAS = ["=HYPERLINK(\"http://evil\",\"x\")", "+1+1", "-2+3", "@SUM(A1)", "=cmd|' /C calc'!A0"]


def test_text_that_looks_like_a_formula_is_stored_as_text(ha, users, views, tmp_path):
    tom = users["Tom"]
    for i, f in enumerate(FORMULAS):
        assert ha.call(views.EntriesView, "post", tom, {**DOSE, "person": f, "medication": f, "notes": f,
                                                         "taken_at": f"2026-12-06 1{i}:00"})[0] == 200
    with open(ha.rt.store.csv_path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            for key in ("person", "medication", "notes", "logged_by"):
                assert not row[key].startswith(("=", "+", "-", "@")), row[key]
    from dosary.store import DoseStore
    fresh = DoseStore(ha.hass)
    fresh._load()
    names = {e["person"] for e in fresh.entries}
    assert set(f.strip() for f in FORMULAS) <= names
    assert not fresh.problems


def test_forged_notification_actions_are_ignored(engine_ha, users, views):
    ha = engine_ha
    body = _seed(ha, users, views)
    rid = body["settings"]["reminders"][0]["id"]
    count = len(ha.rt.store.entries)
    import types
    from homeassistant.util import dt as dt_util
    now = dt_util.now()
    for action in [f"{ACTION_TAKEN}|{rid}|{int((now + timedelta(days=30)).timestamp())}",
                   f"{ACTION_TAKEN}|{rid}|{int((now - timedelta(days=400)).timestamp())}",
                   f"{ACTION_TAKEN}|{rid}|99999999999999999999", f"{ACTION_TAKEN}|{rid}", f"{ACTION_TAKEN}|nope|{int(now.timestamp())}",
                   "garbage", ""]:
        event = types.SimpleNamespace(data={"action": action}, context=types.SimpleNamespace(user_id="u1"))
        ha.run(ha.rt.engine.async_handle_action(event))
    assert len(ha.rt.store.entries) == count


# --- data safety ---------------------------------------------------------------------------------


def test_concurrent_writes_are_not_lost(ha, users):
    store = ha.rt.store

    async def many():
        await asyncio.gather(*(store.async_add({**DOSE, "taken_at": f"2026-12-07 {h:02d}:{m:02d}"}, "Tom")
                               for h in range(10) for m in (0, 30)))

    ha.run(many())
    from dosary.store import DoseStore
    fresh = DoseStore(ha.hass)
    fresh._load()
    assert len(fresh.entries) == 20 and not fresh.problems


def test_a_failed_write_keeps_the_previous_file(ha, users, views, monkeypatch):
    _seed(ha, users, views)
    path = ha.rt.store.csv_path
    before = open(path, "rb").read()

    def broken(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", broken)
    with pytest.raises(OSError):
        ha.run(ha.rt.store.async_add({**DOSE, "taken_at": "2026-12-08 10:00"}, "Tom"))
    monkeypatch.undo()
    assert open(path, "rb").read() == before
