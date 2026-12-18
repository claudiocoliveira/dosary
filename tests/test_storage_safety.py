import json
import os

import pytest

from support import Harness
from dosary.store import StorageDamaged

GOOD_CSV = "\ufeffid;taken_at;person;medication;dose_amount;dose_unit;status;notes;logged_by\r\n" \
    "a1;2026-12-01 08:00;Anna;Paracetamol;500;mg;taken;;Tom\r\n" \
    "a2;2026-12-01 20:00;Anna;Paracetamol;500;mg;taken;;Tom\r\n"
EXCEL_CSV = "\ufeffid,taken_at,person,medication,dose_amount,dose_unit,status,notes,logged_by\r\n" \
    "a1,01/12/2026 08:00,Anna,Paracetamol,500,mg,taken,,Tom\r\n"
BAD_DATES = GOOD_CSV.replace("2026-12-01 20:00", "01/12/2026 20:00")


def _folder(tmp_path):
    folder = tmp_path / "dosary"
    folder.mkdir(exist_ok=True)
    return folder


def _start(tmp_path, csv_text=None, settings_text=None):
    folder = _folder(tmp_path)
    if csv_text is not None:
        (folder / "doses.csv").write_text(csv_text, encoding="utf-8", newline="")
    if settings_text is not None:
        (folder / "settings.json").write_text(settings_text, encoding="utf-8")
    return Harness(tmp_path)


def _baks(tmp_path, name):
    return sorted(p for p in os.listdir(_folder(tmp_path)) if p.startswith(name + ".") and p.endswith(".bak"))


@pytest.mark.parametrize("csv_text", [EXCEL_CSV, BAD_DATES, "\ufeffnot;a;dose;file\r\n1;2;3;4\r\n", b"\xff\xfe\x00bad".decode("latin-1")])
def test_damaged_csv_is_kept_backed_up_and_not_overwritten(tmp_path, csv_text, users, views):
    h = _start(tmp_path, csv_text)
    try:
        path = _folder(tmp_path) / "doses.csv"
        assert path.read_text(encoding="utf-8", newline="") == csv_text
        baks = _baks(tmp_path, "doses.csv")
        assert len(baks) == 1 and (_folder(tmp_path) / baks[0]).read_text(encoding="utf-8", newline="") == csv_text
        store = h.rt.store
        assert store.read_only and store.problems[0]["file"] == "doses.csv" and store.problems[0]["backup"] == baks[0]
        status, _ = h.call(views.EntriesView, "post", users["Tom"], {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"})
        assert status == 409
        with pytest.raises(StorageDamaged):
            h.run(store.async_add({"person": "Anna", "medication": "X", "taken_at": "2026-12-06 10:00"}, "Tom"))
        assert path.read_text(encoding="utf-8", newline="") == csv_text
        _, body = h.call(views.DataView, "get", users["Tom"])
        assert body["problems"] == store.problems
    finally:
        h.loop.close()


def test_partly_damaged_csv_lists_the_bad_lines(tmp_path):
    h = _start(tmp_path, BAD_DATES)
    try:
        p = h.rt.store.problems[0]
        assert (p["kind"], p["count"], p["lines"]) == ("lines", 1, [3])
        assert [e["id"] for e in h.rt.store.entries] == ["a1"]
    finally:
        h.loop.close()


def test_damaged_settings_are_kept_and_nothing_is_written(tmp_path, users, views):
    broken = '{"people": ["Anna", "Tom"], "medications": [ '
    h = _start(tmp_path, GOOD_CSV, broken)
    try:
        settings = _folder(tmp_path) / "settings.json"
        assert settings.read_text(encoding="utf-8") == broken
        assert len(_baks(tmp_path, "settings.json")) == 1
        assert h.rt.store.problems[0]["kind"] == "unreadable"
        body = json.loads(json.dumps(h.rt.store.snapshot()["settings"]))
        assert h.call(views.SettingsView, "put", users["Tom"], body)[0] == 409
        assert h.call(views.PersonView, "post", users["Tom"], {"name": "Anna", "new_name": "Ana"})[0] == 409
        assert settings.read_text(encoding="utf-8") == broken
    finally:
        h.loop.close()


def test_backup_is_not_repeated_for_the_same_content(tmp_path):
    for _ in range(3):
        _start(tmp_path, EXCEL_CSV).loop.close()
    assert len(_baks(tmp_path, "doses.csv")) == 1


def test_fixed_file_unlocks_on_the_next_load(tmp_path, users, views):
    _start(tmp_path, EXCEL_CSV).loop.close()
    h = _start(tmp_path, GOOD_CSV)
    try:
        assert not h.rt.store.read_only and len(h.rt.store.entries) == 2
        assert h.call(views.EntriesView, "post", users["Tom"], {"person": "Anna", "medication": "Paracetamol", "taken_at": "2026-12-06 10:00"})[0] == 200
        assert len(_baks(tmp_path, "doses.csv")) == 1
    finally:
        h.loop.close()


def test_good_files_are_not_rewritten_on_load(tmp_path):
    from dosary.store import DoseStore
    h = _start(tmp_path, GOOD_CSV)
    try:
        csv_path = _folder(tmp_path) / "doses.csv"
        settings_path = _folder(tmp_path) / "settings.json"
        before = (csv_path.read_bytes(), settings_path.read_bytes())
        os.utime(csv_path, (1_000_000, 1_000_000))
        os.utime(settings_path, (1_000_000, 1_000_000))
        store = DoseStore(h.hass)
        store._load()
        assert os.path.getmtime(csv_path) == 1_000_000 and os.path.getmtime(settings_path) == 1_000_000
        assert (csv_path.read_bytes(), settings_path.read_bytes()) == before
        assert not store.read_only and len(store.entries) == 2 and _baks(tmp_path, "doses.csv") == []
    finally:
        h.loop.close()


def test_missing_files_are_created(tmp_path):
    h = _start(tmp_path)
    try:
        assert (_folder(tmp_path) / "doses.csv").exists() and (_folder(tmp_path) / "settings.json").exists()
        assert not h.rt.store.read_only
    finally:
        h.loop.close()


def test_startup_notification_lists_the_problem(tmp_path):
    from homeassistant.components import persistent_notification
    h = _start(tmp_path, BAD_DATES)
    try:
        persistent_notification.created.clear()
        h.rt.t = lambda lang, key, **k: key + (":" + ",".join(f"{a}={b}" for a, b in sorted(k.items())) if k else "")
        h.rt._notify_problems()
        message = persistent_notification.created[-1]
        text = json.dumps(message)
        assert "storage.lines" in text and "lines=3" in text and "doses.csv" in text
    finally:
        h.loop.close()
