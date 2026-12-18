import json
import os

import pytest

from support import Harness
from dosary.logic import InvalidInput

DOSE = {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00", "dose_amount": "500", "dose_unit": "mg"}


def reload(ha, tmp_path):
    fresh = Harness(tmp_path)
    return fresh, fresh.rt.store


def test_doses_survive_a_restart(ha, tmp_path):
    store = ha.rt.store
    entry = ha.run(store.async_add(DOSE, "Tom"))
    ha.run(store.async_update(entry["id"], {**DOSE, "taken_at": "2026-12-06 11:00"}))
    second = ha.run(store.async_add({**DOSE, "person": "Mia"}, "Anna"))
    ha.run(store.async_delete(second["id"]))
    fresh, again = reload(ha, tmp_path)
    assert [(e["taken_at"], e["logged_by"]) for e in again.entries] == [("2026-12-06 11:00", "Tom")]
    assert "Anna" in again.settings["people"] and "Paracetamol" in [m["name"] for m in again.settings["medications"]]
    fresh.loop.close()


def test_csv_is_semicolon_separated_with_a_header(ha):
    ha.run(ha.rt.store.async_add(DOSE, "Tom"))
    with open(ha.rt.store.csv_path, encoding="utf-8-sig") as f:
        lines = f.read().splitlines()
    assert lines[0] == "id;taken_at;person;medication;dose_amount;dose_unit;status;notes;logged_by"
    assert lines[1].split(";")[1:6] == ["2026-12-06 10:00", "Anna", "Paracetamol", "500", "mg"]


def test_invalid_csv_lines_make_the_store_read_only(ha, tmp_path):
    with open(ha.rt.store.csv_path, "a", encoding="utf-8") as f:
        f.write("x1;not a date;Anna;Paracetamol;;;taken;;Tom\n")
        f.write(";2026-12-06 09:00;Anna;Paracetamol;;;taken;;Tom\n")
    before = open(ha.rt.store.csv_path, encoding="utf-8").read()
    fresh, again = reload(ha, tmp_path)
    assert again.read_only and again.problems[0]["lines"] == [2]
    assert len(again.entries) == 1 and again.entries[0]["id"]
    assert open(again.csv_path, encoding="utf-8").read() == before
    fresh.loop.close()


def test_broken_settings_file_is_kept(ha, tmp_path):
    with open(ha.rt.store.settings_path, "w", encoding="utf-8") as f:
        f.write("{ not json")
    fresh, again = reload(ha, tmp_path)
    assert again.read_only and again.settings["people"] == []
    assert open(again.settings_path, encoding="utf-8").read() == "{ not json"
    fresh.loop.close()


def test_settings_file_is_valid_json(ha):
    ha.run(ha.rt.store.async_save_settings({"people": ["Anna"], "alarm_mode": False}))
    with open(ha.rt.store.settings_path, encoding="utf-8") as f:
        data = json.load(f)
    assert data["people"] == ["Anna"] and data["alarm_mode"] is False
    assert not os.path.exists(ha.rt.store.settings_path + ".tmp")


def test_unknown_entry(ha):
    with pytest.raises(KeyError):
        ha.run(ha.rt.store.async_delete("nope"))
    with pytest.raises(KeyError):
        ha.run(ha.rt.store.async_update("nope", DOSE))


def test_logging_with_a_reminder_replaces_the_previous_one(ha):
    store = ha.rt.store
    ha.run(store.async_add(DOSE, "Tom", reminder=(8, 3)))
    ha.run(store.async_add({**DOSE, "taken_at": "2026-12-07 10:00"}, "Tom", reminder=(12, 2)))
    reminders = [r for r in store.settings["reminders"] if r["person"] == "Anna"]
    assert len(reminders) == 1 and reminders[0]["interval_h"] == 12 and reminders[0]["ends_at"] == "2026-12-08 22:00"


def test_editing_a_dose_moves_its_reminder(ha):
    store = ha.rt.store
    entry = ha.run(store.async_add(DOSE, "Tom", reminder=(8, 3)))
    ha.run(store.async_update(entry["id"], {**DOSE, "taken_at": "2026-12-06 12:00"}))
    assert store.settings["reminders"][0]["ends_at"] == "2026-12-09 04:00"


def test_skips_are_kept_when_settings_are_saved(ha):
    store = ha.rt.store
    ha.run(store.async_add(DOSE, "Tom", reminder=(8, 3)))
    rid = store.settings["reminders"][0]["id"]
    ha.run(store.async_set_skip(rid, "u2", "2026-12-06 18:00"))
    settings = store.snapshot()["settings"]
    settings["reminders"][0]["skips"] = {}
    ha.run(store.async_save_settings(settings))
    assert store.settings["reminders"][0]["skips"] == {"u2": "2026-12-06 18:00"}
    ha.run(store.async_set_skip(rid, "u2", None))
    assert store.settings["reminders"][0]["skips"] == {}


def test_rename_medication(ha):
    store = ha.rt.store
    ha.run(store.async_save_settings({"medications": [{"name": "Paracetamol", "max_per_day": 4}, {"name": "Ibuprofen", "max_per_day": 3}]}))
    ha.run(store.async_add(DOSE, "Tom", reminder=(8, 3)))
    with pytest.raises(InvalidInput):
        ha.run(store.async_rename_medication("Paracetamol", "ibuprofen"))
    result = ha.run(store.async_rename_medication("Paracetamol", "ibuprofen", merge=True))
    assert result == {"name": "Ibuprofen", "merged": True}
    assert [m["name"] for m in store.settings["medications"]] == ["Ibuprofen"]
    assert store.settings["medications"][0]["max_per_day"] == 3
    assert store.entries[0]["medication"] == "Ibuprofen" and store.settings["reminders"][0]["medication"] == "Ibuprofen"
    assert ha.run(store.async_rename_medication("Ibuprofen", "Ibuprofen 400")) == {"name": "Ibuprofen 400", "merged": False}
    with pytest.raises(KeyError):
        ha.run(store.async_rename_medication("Nothing", "X"))


def test_merging_keeps_one_interval_reminder_per_person(ha):
    store = ha.rt.store
    ha.run(store.async_add(DOSE, "Tom", reminder=(8, 3)))
    ha.run(store.async_add({**DOSE, "medication": "Ibuprofen"}, "Tom", reminder=(6, 2)))
    ha.run(store.async_rename_medication("Paracetamol", "Ibuprofen", merge=True))
    reminders = store.settings["reminders"]
    assert len(reminders) == 1 and reminders[0]["interval_h"] == 6
