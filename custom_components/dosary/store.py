from __future__ import annotations

import asyncio
import copy
import csv
import filecmp
import json
import logging
import os
import shutil
import uuid
from datetime import datetime

from homeassistant.core import HomeAssistant

from .const import CSV_FILE, DATA_DIR, SETTINGS_FILE
from .logic import InvalidInput, _name, clean_avatar, clean_entry, clean_settings, clean_skips, clean_user_languages, follow_edited_dose, ensure_names, reminder_from_dose, same

_LOGGER = logging.getLogger(__name__)

FIELDS = ["id", "taken_at", "person", "medication", "dose_amount", "dose_unit", "status", "notes", "logged_by"]
MAX_LISTED_LINES = 10
TEXT_FIELDS = ("person", "medication", "notes", "logged_by")
FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


def to_csv_text(value: str) -> str:
    """Stop spreadsheets from running text as a formula when the file is opened."""
    value = str(value or "")
    return "'" + value if value.startswith(FORMULA_START) else value


def from_csv_text(value: str) -> str:
    value = str(value or "")
    return value[1:] if value.startswith("'") and value[1:].startswith(FORMULA_START) else value


class StorageDamaged(InvalidInput):
    def __init__(self) -> None:
        super().__init__("storage_damaged")


def backup(path: str) -> str:
    """Copy a file that could not be read next to it, once per distinct content."""
    folder, name = os.path.split(path)
    for existing in sorted(os.listdir(folder)):
        if existing.startswith(name + ".") and existing.endswith(".bak") and filecmp.cmp(path, os.path.join(folder, existing), shallow=False):
            return existing
    target = f"{name}.{datetime.now().strftime('%Y%m%d-%H%M%S')}.bak"
    shutil.copy2(path, os.path.join(folder, target))
    return target


class DoseStore:
    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.folder = hass.config.path(DATA_DIR)
        self.csv_path = os.path.join(self.folder, CSV_FILE)
        self.settings_path = os.path.join(self.folder, SETTINGS_FILE)
        self.entries: list[dict] = []
        self.settings: dict = clean_settings({})
        self.lock = asyncio.Lock()
        self.problems: list[dict] = []
        self.needs_permissions = False

    async def async_load(self) -> None:
        await self.hass.async_add_executor_job(self._load)

    def _load(self) -> None:
        """Read both files without ever writing to them.

        A file that cannot be read in full is copied to a .bak file and left untouched;
        Dosary then stays read-only until the file is fixed and the integration reloaded.
        """
        os.makedirs(self.folder, exist_ok=True)
        self.problems = []

        entries: list[dict] = []
        if os.path.exists(self.csv_path):
            bad: list[int] = []
            try:
                with open(self.csv_path, newline="", encoding="utf-8-sig") as f:
                    reader = csv.DictReader(f, delimiter=";")
                    if reader.fieldnames is not None and not {"taken_at", "person", "medication"} <= set(reader.fieldnames):
                        raise ValueError("missing columns")
                    for row in reader:
                        try:
                            if None in row:
                                raise InvalidInput("bad_request")
                            row = {k: from_csv_text(v) if k in TEXT_FIELDS else v for k, v in row.items()}
                            entry = clean_entry(row)
                        except InvalidInput:
                            bad.append(reader.line_num)
                            continue
                        entry["id"] = (row.get("id") or "").strip() or uuid.uuid4().hex[:12]
                        entry["logged_by"] = (row.get("logged_by") or "").strip()
                        entries.append(entry)
                if bad:
                    self._problem(self.csv_path, "lines", bad)
            except (OSError, UnicodeDecodeError, ValueError, csv.Error) as err:
                _LOGGER.error("Could not read %s: %s", self.csv_path, err)
                entries = []
                self._problem(self.csv_path, "unreadable", [])
        self.entries = entries

        if os.path.exists(self.settings_path):
            try:
                with open(self.settings_path, encoding="utf-8") as f:
                    raw = json.load(f)
                if not isinstance(raw, dict):
                    raise ValueError("not an object")
                self.settings = clean_settings(raw)
                self.needs_permissions = "permissions" not in raw
            except (OSError, UnicodeDecodeError, ValueError) as err:
                _LOGGER.error("Could not read %s: %s", self.settings_path, err)
                self.settings = clean_settings({})
                self._problem(self.settings_path, "unreadable", [])
        else:
            self.needs_permissions = True

        if not self.problems:
            if not os.path.exists(self.csv_path):
                self._write_entries()
            if not os.path.exists(self.settings_path):
                self._write_settings()

    def _problem(self, path: str, kind: str, lines: list[int]) -> None:
        try:
            copy_name = backup(path)
        except OSError as err:
            _LOGGER.error("Could not back up %s: %s", path, err)
            copy_name = ""
        name = os.path.basename(path)
        if kind == "lines":
            _LOGGER.error("%d line(s) of %s could not be read (lines %s). Dosary is read-only until the file is fixed; a copy was saved as %s",
                          len(lines), path, ", ".join(map(str, lines[:MAX_LISTED_LINES])), copy_name)
        else:
            _LOGGER.error("%s could not be read. Dosary is read-only until the file is fixed; a copy was saved as %s", path, copy_name)
        self.problems.append({"file": name, "kind": kind, "lines": lines[:MAX_LISTED_LINES], "count": len(lines), "backup": copy_name})

    @property
    def read_only(self) -> bool:
        return bool(self.problems)

    def _check_writable(self) -> None:
        if self.problems:
            raise StorageDamaged()

    def _write_all(self) -> None:
        if self.problems:
            raise StorageDamaged()
        self._write_entries()
        self._write_settings()

    def _write_entries(self) -> None:
        tmp = self.csv_path + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, delimiter=";", extrasaction="ignore")
            writer.writeheader()
            for e in sorted(self.entries, key=lambda x: x["taken_at"]):
                writer.writerow({k: to_csv_text(v) if k in TEXT_FIELDS else v for k, v in e.items()})
        os.replace(tmp, self.csv_path)

    def _write_settings(self) -> None:
        tmp = self.settings_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.settings_path)

    def snapshot(self) -> dict:
        settings = copy.deepcopy(self.settings)
        settings.pop("permissions", None)
        settings.pop("user_languages", None)
        return {"entries": copy.deepcopy(self.entries), "settings": settings}

    async def async_add(self, data, user: str, reminder: tuple[float, float] | None = None) -> dict:
        self._check_writable()
        entry = clean_entry(data)
        entry["id"] = uuid.uuid4().hex[:12]
        entry["logged_by"] = user
        async with self.lock:
            self.entries.append(entry)
            ensure_names(self.settings, entry["person"], entry["medication"])
            if reminder:
                self.settings["reminders"] = [
                    r for r in self.settings["reminders"]
                    if not (r["mode"] == "interval" and same(r["person"], entry["person"])
                            and same(r["medication"], entry["medication"]))
                ]
                self.settings["reminders"].append(reminder_from_dose(entry, *reminder))
            await self.hass.async_add_executor_job(self._write_all)
        return entry

    async def async_update(self, entry_id: str, data) -> None:
        self._check_writable()
        clean = clean_entry(data)
        async with self.lock:
            for e in self.entries:
                if e["id"] == entry_id:
                    old = dict(e)
                    e.update(clean)
                    follow_edited_dose(self.settings["reminders"], old, e)
                    break
            else:
                raise KeyError(entry_id)
            ensure_names(self.settings, clean["person"], clean["medication"])
            await self.hass.async_add_executor_job(self._write_all)

    async def async_delete(self, entry_id: str) -> None:
        self._check_writable()
        async with self.lock:
            before = len(self.entries)
            self.entries = [e for e in self.entries if e["id"] != entry_id]
            if len(self.entries) == before:
                raise KeyError(entry_id)
            await self.hass.async_add_executor_job(self._write_all)

    async def async_save_settings(self, raw: dict) -> None:
        self._check_writable()
        clean = clean_settings(raw)
        async with self.lock:
            current = {r["id"]: r.get("skips", {}) for r in self.settings.get("reminders", [])}
            for r in clean["reminders"]:
                r["skips"] = dict(current.get(r["id"], {}))
            clean["permissions"] = copy.deepcopy(self.settings.get("permissions", {}))
            clean["person_info"] = copy.deepcopy(self.settings.get("person_info", {}))
            clean["user_languages"] = copy.deepcopy(self.settings.get("user_languages", {}))
            self.settings = clean_settings(clean)
            await self.hass.async_add_executor_job(self._write_all)

    async def async_set_language(self, user_id: str, choice: str, detected: str) -> None:
        self._check_writable()
        async with self.lock:
            languages = dict(self.settings.get("user_languages", {}))
            languages[user_id] = {"choice": choice, "detected": detected}
            self.settings["user_languages"] = clean_user_languages(languages)
            await self.hass.async_add_executor_job(self._write_all)

    async def async_set_permissions(self, perms: dict[str, list[str]]) -> None:
        self._check_writable()
        async with self.lock:
            self.settings["permissions"] = perms
            self.needs_permissions = False
            await self.hass.async_add_executor_job(self._write_all)

    async def async_rename_medication(self, old: str, new: str, merge: bool = False) -> dict:
        self._check_writable()
        old, new = _name(old), _name(new)
        if not old or not new:
            raise InvalidInput("bad_request")
        async with self.lock:
            meds = self.settings["medications"]
            known = any(same(m["name"], old) for m in meds) or any(same(e["medication"], old) for e in self.entries)
            if not known:
                raise KeyError(old)
            target = None
            if not same(old, new):
                target = next((m["name"] for m in meds if same(m["name"], new)), None) or next(
                    (e["medication"] for e in self.entries if same(e["medication"], new)), None
                )
            if target and not merge:
                raise InvalidInput("name_taken")
            final = target or new

            for e in self.entries:
                if same(e["medication"], old):
                    e["medication"] = final
            if target:
                source = next((m for m in meds if same(m["name"], old)), None)
                dest = next((m for m in meds if same(m["name"], target)), None)
                if source and dest:
                    if not dest.get("notes"):
                        dest["notes"] = source.get("notes", "")
                    have = {p["person"].casefold() for p in dest.get("posology", [])}
                    dest["posology"] = [*dest.get("posology", []), *(p for p in source.get("posology", []) if p["person"].casefold() not in have)]
                self.settings["medications"] = [m for m in meds if not same(m["name"], old)]
                if not any(same(m["name"], final) for m in self.settings["medications"]):
                    self.settings["medications"].append({"name": final, "min_interval_h": 0, "max_per_day": 0})
                kept = {r["person"].casefold() for r in self.settings["reminders"]
                        if r["mode"] == "interval" and same(r["medication"], final)}
                self.settings["reminders"] = [
                    r for r in self.settings["reminders"]
                    if not (r["mode"] == "interval" and same(r["medication"], old) and r["person"].casefold() in kept)
                ]
            else:
                for m in meds:
                    if same(m["name"], old):
                        m["name"] = final
                if not any(same(m["name"], final) for m in meds):
                    meds.append({"name": final, "min_interval_h": 0, "max_per_day": 0})
            for r in self.settings["reminders"]:
                if same(r["medication"], old):
                    r["medication"] = final
            self.settings = clean_settings(self.settings)
            await self.hass.async_add_executor_job(self._write_all)
        return {"name": final, "merged": bool(target)}

    async def async_update_person(self, name: str, new_name: str | None = None, avatar: str | None = None,
                                  user_id: str | None = None, merge: bool = False) -> dict:
        self._check_writable()
        old = _name(name)
        new = _name(new_name) if new_name is not None else old
        if not old or not new:
            raise InvalidInput("bad_request")
        async with self.lock:
            people = self.settings["people"]
            current = next((p for p in people if same(p, old)), None)
            if current is None:
                raise KeyError(old)
            info = dict(self.settings.get("person_info", {}).get(current, {}))
            if avatar is not None:
                info["avatar"] = clean_avatar(avatar)
            if user_id is not None:
                info["user_id"] = str(user_id)[:64]
            target = None if same(current, new) else next((p for p in people if same(p, new)), None)
            if target and not merge:
                raise InvalidInput("name_taken")
            final = target or new
            infos = {k: v for k, v in self.settings.get("person_info", {}).items() if not same(k, current)}
            if target:
                kept = infos.get(target, {})
                info = {"avatar": kept.get("avatar") or info.get("avatar", ""),
                        "user_id": kept.get("user_id") or info.get("user_id", "")}
                self.settings["people"] = [p for p in people if not same(p, current)]
            else:
                self.settings["people"] = [final if same(p, current) else p for p in people]
            infos[final] = info
            self.settings["person_info"] = infos
            for e in self.entries:
                if same(e["person"], current):
                    e["person"] = final
            for r in self.settings["reminders"]:
                if same(r["person"], current):
                    r["person"] = final
            for m in self.settings["medications"]:
                rows = m.get("posology", [])
                if target and any(same(p["person"], target) for p in rows):
                    rows = [p for p in rows if not same(p["person"], current)]
                m["posology"] = [{**p, "person": final} if same(p["person"], current) else p for p in rows]
            self.settings = clean_settings(self.settings)
            await self.hass.async_add_executor_job(self._write_all)
        return {"name": final, "merged": bool(target)}

    async def async_set_skip(self, reminder_id: str, user_id: str, when: str | None) -> None:
        self._check_writable()
        async with self.lock:
            reminder = next((r for r in self.settings["reminders"] if r["id"] == reminder_id), None)
            if reminder is None:
                raise KeyError(reminder_id)
            skips = dict(reminder.get("skips", {}))
            if when:
                skips[user_id] = when
            else:
                skips.pop(user_id, None)
            reminder["skips"] = clean_skips(skips)
            await self.hass.async_add_executor_job(self._write_all)
