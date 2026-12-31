import copy

DOSE = {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"}


def test_data_lists_users_for_admins_only(ha, users, views):
    status, body = ha.call(views.DataView, "get", users["Tom"])
    assert status == 200
    assert [u["name"] for u in body["users"]] == ["Anna", "Mia", "Tom"]
    assert "admin" in body["me"]["perms"]
    assert body["targets"]["mobile_app_pixel_8"]["account"] == "Tom"

    status, body = ha.call(views.DataView, "get", users["Mia"])
    assert status == 200
    assert "users" not in body
    assert "permissions" not in body["settings"]


def test_only_admins_change_permissions(ha, users, views):
    status, _ = ha.call(views.PermissionsView, "put", users["Mia"], {"permissions": {"u3": ["admin"]}})
    assert status == 403


def test_ha_admin_is_always_dosary_admin(ha, users, views):
    ha.rt.store.settings["permissions"]["u1"] = ["log"]
    status, body = ha.call(views.DataView, "get", users["Tom"])
    assert "admin" in body["me"]["perms"]
    assert next(u for u in body["users"] if u["name"] == "Tom")["ha_admin"] is True


def test_last_admin_cannot_be_removed(ha, users, views, monkeypatch):
    monkeypatch.setattr(users["Tom"], "is_admin", False)
    status, body = ha.call(views.PermissionsView, "put", users["Tom"], {"permissions": {"u1": ["log"]}})
    assert status == 409
    assert body["message"] == "errors.last_admin"


def test_admin_can_step_down_once_there_is_another(ha, users, views, monkeypatch):
    monkeypatch.setattr(users["Tom"], "is_admin", False)
    status, _ = ha.call(views.PermissionsView, "put", users["Tom"], {"permissions": {"u2": ["admin"], "u1": ["log"]}})
    assert status == 200
    assert ha.rt.store.settings["permissions"]["u1"] == ["log"]


def test_upgrade_makes_ha_admins_dosary_admins(ha, users):
    import asyncio
    ha.rt.store.needs_permissions = True
    ha.loop.run_until_complete(ha.rt.async_setup())
    assert ha.rt.store.settings["permissions"]["u1"] == ["admin"]
    assert "admin" not in ha.rt.store.settings["permissions"]["u2"]


def _log_only(ha, users, views):
    status, _ = ha.call(views.PermissionsView, "put", users["Tom"], {"permissions": {"u3": ["log"]}})
    assert status == 200
    assert ha.call(views.EntriesView, "post", users["Tom"], DOSE)[0] == 200


def test_log_only_account(ha, users, views):
    _log_only(ha, users, views)
    mia = users["Mia"]
    assert ha.call(views.EntriesView, "post", mia, {**DOSE, "taken_at": "2026-12-06 11:00"})[0] == 200
    assert ha.call(views.EntriesView, "post", mia, {**DOSE, "person": "Someone new"})[0] == 403
    assert ha.call(views.EntriesView, "post", mia, {**DOSE, "medication": "New medicine"})[0] == 403
    assert ha.call(views.EntriesView, "post", mia, {**DOSE, "reminder": {"interval_h": 8, "days": 3}})[0] == 403

    tom_entry = next(e for e in ha.rt.store.entries if e["logged_by"] == "Tom")
    mia_entry = next(e for e in ha.rt.store.entries if e["logged_by"] == "Mia")
    assert ha.call(views.EntryView, "delete", mia, None, tom_entry["id"])[0] == 403
    assert ha.call(views.EntryView, "put", mia, {**DOSE, "taken_at": "2026-12-06 11:30"}, mia_entry["id"])[0] == 200
    assert ha.call(views.EntryView, "delete", mia, None, mia_entry["id"])[0] == 200

    assert ha.call(views.RenameMedicationView, "post", mia, {"from": "Paracetamol", "to": "X"})[0] == 403
    assert ha.call(views.TestView, "post", mia)[0] == 403
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["medications"].append({"name": "X", "min_interval_h": 0, "max_per_day": 0})
    assert ha.call(views.SettingsView, "put", mia, settings)[0] == 403


def test_alert_destinations(ha, users, views):
    anna = users["Anna"]
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["notify"] = ["mobile_app_iphone"]
    assert ha.call(views.SettingsView, "put", anna, settings)[0] == 200
    settings["notify"] = ["mobile_app_iphone", "mobile_app_pixel_8"]
    assert ha.call(views.SettingsView, "put", anna, settings)[0] == 403


def test_saving_settings_keeps_permissions(ha, users, views):
    before = copy.deepcopy(ha.rt.store.settings["permissions"])
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["permissions"] = {"u3": ["admin"]}
    assert ha.call(views.SettingsView, "put", users["Tom"], settings)[0] == 200
    assert ha.rt.store.settings["permissions"] == before


def test_data_reports_server_version(ha, users, views):
    from dosary.const import VERSION

    _, body = ha.call(views.DataView, "get", users["Mia"])
    assert body["version"] == VERSION


def test_version_comes_from_the_manifest_only():
    import json
    import os
    import re

    from dosary.const import VERSION

    root = os.path.join(os.path.dirname(__file__), "..", "custom_components", "dosary")
    manifest = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))
    assert VERSION and VERSION == manifest["version"]
    for folder, _, files in os.walk(root):
        for name in files:
            if name == "manifest.json" or not name.endswith((".py", ".js", ".json")):
                continue
            text = open(os.path.join(folder, name), encoding="utf-8").read()
            assert not re.search(rf'["\']{re.escape(VERSION)}["\']', text), name


def test_files_version_shows_a_pending_restart(ha, users, views, tmp_path, monkeypatch):
    import json

    from dosary import const

    assert ha.call(views.DataView, "get", users["Mia"])[1]["files_version"] == const.VERSION
    newer = tmp_path / "manifest.json"
    newer.write_text(json.dumps({"version": "9.9.9"}), encoding="utf-8")
    monkeypatch.setattr(const, "MANIFEST", newer)
    body = ha.call(views.DataView, "get", users["Mia"])[1]
    assert body["files_version"] == "9.9.9" and body["version"] == const.VERSION
    monkeypatch.setattr(const, "MANIFEST", tmp_path / "missing.json")
    assert ha.call(views.DataView, "get", users["Mia"])[1]["files_version"] == ""


def test_bad_requests(ha, users, views):
    tom = users["Tom"]
    assert ha.call(views.EntriesView, "post", tom, {"person": "Anna"})[0] == 400
    assert ha.call(views.EntriesView, "post", tom, ValueError("not json"))[0] == 400
    assert ha.call(views.EntryView, "put", tom, DOSE, "nope")[0] == 404
    assert ha.call(views.EntryView, "delete", tom, None, "nope")[0] == 404
    assert ha.call(views.SettingsView, "put", tom, ["not", "a", "dict"])[0] == 400
    assert ha.call(views.RenameMedicationView, "post", tom, {"from": "Nothing", "to": "X"})[0] == 404
    assert ha.call(views.PersonView, "post", tom, {"name": "Nobody", "avatar": ""})[0] == 404


def test_not_loaded(ha, users, views):
    ha.hass.data.pop("dosary")
    assert ha.call(views.DataView, "get", users["Tom"])[0] == 503


def test_dose_with_reminder(ha, users, views):
    status, body = ha.call(views.EntriesView, "post", users["Tom"], {**DOSE, "reminder": {"interval_h": 8, "days": 3}})
    assert status == 200
    assert body["settings"]["reminders"][0]["ends_at"] == "2026-12-09 02:00"
    assert ha.call(views.EntriesView, "post", users["Tom"], {**DOSE, "reminder": {"interval_h": 0, "days": 3}})[0] == 400


def test_skip_next_alert_for_own_account(ha, users, views):
    tom = users["Tom"]
    _, body = ha.call(views.EntriesView, "post", tom, {**DOSE, "reminder": {"interval_h": 8, "days": 3}})
    rid = body["settings"]["reminders"][0]["id"]
    settings = body["settings"]
    settings["notify"] = ["mobile_app_pixel_8"]
    ha.call(views.SettingsView, "put", tom, settings)
    status, body = ha.call(views.SkipView, "post", tom, {"at": "2026-12-06 18:00"}, rid)
    assert status == 200 and body["account"] == "Tom" and body["devices"] == ["Tom's Pixel"]
    assert body["settings"]["reminders"][0]["skips"] == {"u1": "2026-12-06 18:00"}
    assert ha.call(views.SkipView, "post", tom, {"at": "tomorrow"}, rid)[0] == 400
    assert ha.call(views.SkipView, "post", tom, {"at": "2026-12-06 18:00"}, "nope")[0] == 404
    assert ha.call(views.SkipView, "post", users["Anna"], {"at": "2026-12-06 18:00"}, rid)[0] == 400
    status, body = ha.call(views.SkipView, "delete", tom, None, rid)
    assert status == 200 and body["settings"]["reminders"][0]["skips"] == {}


def test_test_alert(ha, users, views):
    status, body = ha.call(views.TestView, "post", users["Tom"])
    assert status == 200 and "sent_to" in body


def test_rename_conflict_and_merge(ha, users, views):
    tom = users["Tom"]
    ha.call(views.EntriesView, "post", tom, DOSE)
    ha.call(views.EntriesView, "post", tom, {**DOSE, "medication": "Ibuprofen"})
    assert ha.call(views.RenameMedicationView, "post", tom, {"from": "Paracetamol", "to": "ibuprofen"})[0] == 409
    status, body = ha.call(views.RenameMedicationView, "post", tom, {"from": "Paracetamol", "to": "ibuprofen", "merge": True})
    assert status == 200 and body["merged"] and {e["medication"] for e in body["entries"]} == {"Ibuprofen"}


def test_editing_a_dose_cannot_create_people_without_permission(ha, users, views):
    ha.call(views.PermissionsView, "put", users["Tom"], {"permissions": {"u3": ["log"]}})
    ha.call(views.EntriesView, "post", users["Tom"], DOSE)
    _, body = ha.call(views.EntriesView, "post", users["Mia"], {**DOSE, "taken_at": "2026-12-06 11:00"})
    mine = next(e for e in body["entries"] if e["logged_by"] == "Mia")
    assert ha.call(views.EntryView, "put", users["Mia"], {**DOSE, "person": "Someone new"}, mine["id"])[0] == 403
    assert ha.call(views.EntryView, "put", users["Mia"], {**DOSE, "medication": "New medicine"}, mine["id"])[0] == 403


def test_everyone_chooses_their_own_language(ha, users, views):
    status, _ = ha.call(views.LanguageView, "put", users["Mia"], {"language": "pt", "detected": "en-GB"})
    assert status == 200
    assert ha.rt.store.settings["user_languages"]["u3"] == {"choice": "pt", "detected": "en"}
    assert ha.call(views.DataView, "get", users["Mia"])[1]["me"]["language"] == "pt"
    assert ha.call(views.DataView, "get", users["Tom"])[1]["me"]["language"] == "auto"
    assert "user_languages" not in ha.call(views.DataView, "get", users["Tom"])[1]["settings"]


def test_bad_language_is_refused(ha, users, views):
    assert ha.call(views.LanguageView, "put", users["Mia"], {"language": "xx"})[0] == 400
    assert ha.call(views.LanguageView, "put", users["Mia"], ["pt"])[0] == 400
    assert "u3" not in ha.rt.store.settings["user_languages"]


def test_saving_settings_keeps_languages(ha, users, views):
    ha.call(views.LanguageView, "put", users["Anna"], {"language": "de"})
    body = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    body["user_languages"] = {"u2": {"choice": "fr"}}
    assert ha.call(views.SettingsView, "put", users["Tom"], body)[0] == 200
    assert ha.rt.store.settings["user_languages"]["u2"]["choice"] == "de"


def test_language_of_an_account(ha, users, views):
    ha.call(views.LanguageView, "put", users["Mia"], {"language": "auto", "detected": "it"})
    ha.call(views.LanguageView, "put", users["Anna"], {"language": "fr", "detected": "it"})
    assert ha.rt.language_of("u3") == "it"
    assert ha.rt.language_of("u2") == "fr"
    assert ha.rt.language_of("u1") == "en"
    assert ha.rt.language() == "en"


def test_dose_cannot_add_an_interval_reminder_next_to_a_fixed_one(ha, users, views):
    tom = users["Tom"]
    s = ha.rt.store.snapshot()["settings"]
    s["reminders"] = [{"person": "Anna", "medication": "Paracetamol", "mode": "times", "times": ["08:00", "20:00"]}]
    assert ha.call(views.SettingsView, "put", tom, s)[0] == 200
    status, _ = ha.call(views.EntriesView, "post", tom, {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00",
                                                          "reminder": {"interval_h": 8, "days": 3}})
    assert status == 409
    assert ha.rt.store.entries == [] and len(ha.rt.store.settings["reminders"]) == 1
    assert ha.call(views.EntriesView, "post", tom, {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"})[0] == 200
    s = ha.rt.store.snapshot()["settings"]
    s["reminders"][0]["enabled"] = False
    ha.call(views.SettingsView, "put", tom, s)
    status, body = ha.call(views.EntriesView, "post", tom, {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 14:00",
                                                             "reminder": {"interval_h": 8, "days": 3}})
    assert status == 200 and {r["mode"] for r in body["settings"]["reminders"]} == {"times", "interval"}
