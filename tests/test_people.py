import copy

PHOTO = "data:image/jpeg;base64,/9j/AAAA"


def _add_people(ha, users, views, *names):
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["people"] = sorted(set(settings["people"]) | set(names))
    assert ha.call(views.SettingsView, "put", users["Tom"], settings)[0] == 200


def test_profiles_carry_ha_pictures(ha, users, views):
    _, body = ha.call(views.DataView, "get", users["Mia"])
    pics = {p["name"]: p["picture"] for p in body["profiles"]}
    assert pics["Tom"] == "/api/image/serve/tom/512x512" and pics["Anna"] == ""


def test_admin_links_and_sets_photo(ha, users, views):
    _add_people(ha, users, views, "Anna")
    status, body = ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "user_id": "u2", "avatar": PHOTO})
    assert status == 200
    assert body["settings"]["person_info"]["Anna"] == {"avatar": PHOTO, "user_id": "u2"}


def test_linked_account_edits_own_person_only(ha, users, views):
    _add_people(ha, users, views, "Anna", "Mia")
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "user_id": "u2"})
    anna = users["Anna"]
    assert ha.call(views.PersonView, "post", anna, {"name": "Anna", "avatar": PHOTO})[0] == 200
    assert ha.call(views.PersonView, "post", anna, {"name": "Anna", "user_id": ""})[0] == 403
    assert ha.call(views.PersonView, "post", anna, {"name": "Mia", "avatar": PHOTO})[0] == 403
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["people"] = [p for p in settings["people"] if p != "Anna"]
    assert ha.call(views.SettingsView, "put", anna, settings)[0] == 403


def test_rename_moves_doses_reminders_and_photo(ha, users, views):
    _add_people(ha, users, views, "Anna")
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "avatar": PHOTO})
    ha.call(views.EntriesView, "post", users["Tom"], {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"})
    status, body = ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "new_name": "Ana"})
    assert status == 200
    assert "Ana" in body["settings"]["people"] and "Anna" not in body["settings"]["people"]
    assert body["settings"]["person_info"]["Ana"]["avatar"] == PHOTO
    assert all(e["person"] != "Anna" for e in body["entries"])


def test_rename_to_existing_name_needs_merge(ha, users, views):
    _add_people(ha, users, views, "Anna", "Ana")
    assert ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "new_name": "Ana"})[0] == 409
    status, body = ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "new_name": "Ana", "merge": True})
    assert status == 200 and body["merged"] and "Anna" not in body["settings"]["people"]


def test_settings_save_keeps_photos_and_drops_removed_people(ha, users, views):
    _add_people(ha, users, views, "Anna", "Mia")
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "avatar": PHOTO})
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Mia", "avatar": PHOTO})
    settings = copy.deepcopy(ha.rt.store.snapshot()["settings"])
    settings["person_info"] = {}
    settings["people"] = [p for p in settings["people"] if p != "Mia"]
    assert ha.call(views.SettingsView, "put", users["Tom"], settings)[0] == 200
    assert set(ha.rt.store.settings["person_info"]) == {"Anna"}


def test_bad_photo_is_ignored(ha, users, views):
    _add_people(ha, users, views, "Anna")
    _, body = ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "avatar": "javascript:alert(1)"})
    assert "Anna" not in body["settings"]["person_info"]


def test_linked_account_cannot_merge_its_person(ha, users, views):
    _add_people(ha, users, views, "Anna", "Mia")
    ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "user_id": "u2"})
    ha.call(views.EntriesView, "post", users["Tom"], {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"})
    anna = users["Anna"]
    assert ha.call(views.PersonView, "post", anna, {"name": "Anna", "new_name": "Mia", "merge": True})[0] == 403
    assert ha.call(views.PersonView, "post", anna, {"name": "Anna", "new_name": "Mia"})[0] == 409
    people = ha.rt.store.settings["people"]
    assert "Anna" in people and "Mia" in people
    assert ha.rt.store.settings["person_info"]["Anna"]["user_id"] == "u2"
    assert any(e["person"] == "Anna" for e in ha.rt.store.entries)
    assert ha.call(views.PersonView, "post", anna, {"name": "Anna", "new_name": "Annie"})[0] == 200


def test_admin_can_still_merge(ha, users, views):
    _add_people(ha, users, views, "Anna", "Mia")
    status, body = ha.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "new_name": "Mia", "merge": True})
    assert status == 200 and body["merged"]
