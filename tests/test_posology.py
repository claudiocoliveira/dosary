from support import at  # noqa: F401
from dosary.logic import clean_posology, clean_settings

PEOPLE = ["Anna", "Tom"]


def test_posology_is_cleaned():
    rows = clean_posology([
        {"person": "tom", "amount": "12", "unit": "drops"},
        {"person": "Anna", "amount": "9,0", "unit": "drops"},
        {"person": "Anna", "amount": "3", "unit": "drops"},
        {"person": "Nobody", "amount": "1", "unit": "mg"},
        {"person": "Tom", "amount": "x", "unit": "mg"},
        {"person": "Tom", "amount": "", "unit": "mg"},
        "bad",
    ], PEOPLE)
    assert rows == [{"person": "Anna", "amount": "9", "unit": "drops"}, {"person": "Tom", "amount": "12", "unit": "drops"}]
    assert clean_posology([{"person": "Anna", "amount": "1", "unit": "litres"}], PEOPLE) == []
    assert clean_posology(None, PEOPLE) == []


def test_medications_keep_notes_and_drop_posology_of_removed_people():
    s = clean_settings({"people": ["Anna"], "medications": [{"name": "Drops", "notes": "  Shake first " + "x" * 400,
                        "posology": [{"person": "Anna", "amount": "9", "unit": "drops"}, {"person": "Tom", "amount": "12", "unit": "drops"}]}]})
    m = s["medications"][0]
    assert m["notes"].startswith("Shake first") and len(m["notes"]) == 300
    assert m["posology"] == [{"person": "Anna", "amount": "9", "unit": "drops"}]
    assert clean_settings({"medications": ["Old"]})["medications"][0] == {"name": "Old", "min_interval_h": 0, "max_per_day": 0, "color": "#387CB2", "notes": "", "posology": []}


def test_merging_medications_keeps_notes_and_posology(ha):
    store = ha.rt.store
    ha.run(store.async_save_settings({"people": PEOPLE, "medications": [
        {"name": "A", "notes": "", "posology": [{"person": "Anna", "amount": "9", "unit": "drops"}, {"person": "Tom", "amount": "5", "unit": "ml"}]},
        {"name": "B", "notes": "Keep cold", "posology": [{"person": "Tom", "amount": "12", "unit": "drops"}]},
    ]}))
    ha.run(store.async_rename_medication("A", "B", merge=True))
    m = store.settings["medications"][0]
    assert m["notes"] == "Keep cold"
    assert m["posology"] == [{"person": "Anna", "amount": "9", "unit": "drops"}, {"person": "Tom", "amount": "12", "unit": "drops"}]


def test_renaming_and_merging_people_moves_posology(ha):
    store = ha.rt.store
    ha.run(store.async_save_settings({"people": ["Anna", "Tom", "Mia"], "medications": [
        {"name": "A", "posology": [{"person": "Anna", "amount": "9", "unit": "drops"}, {"person": "Mia", "amount": "3", "unit": "drops"}]},
        {"name": "B", "posology": [{"person": "Anna", "amount": "1", "unit": "tablets"}]},
    ]}))
    ha.run(store.async_update_person("Anna", "Ana"))
    assert [p["person"] for p in store.settings["medications"][0]["posology"]] == ["Ana", "Mia"]
    ha.run(store.async_update_person("Ana", "Mia", merge=True))
    a, b = store.settings["medications"]
    assert a["posology"] == [{"person": "Mia", "amount": "3", "unit": "drops"}]
    assert b["posology"] == [{"person": "Mia", "amount": "1", "unit": "tablets"}]
