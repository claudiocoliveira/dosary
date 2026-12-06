"""Stores doses in a CSV file and settings in a JSON file under /config/dosary."""

from __future__ import annotations

import asyncio
import copy
import csv
import json
import logging
import os
import uuid

from homeassistant.core import HomeAssistant

from .const import CSV_FILE, DATA_DIR, SETTINGS_FILE
from .logic import InvalidInput, _name, clean_entry, clean_settings, clean_skips, follow_edited_dose, ensure_names, reminder_from_dose, same

_LOGGER = logging.getLogger(__name__)

FIELDS = ["id", "taken_at", "person", "medication", "dose_amount", "dose_unit", "status", "notes", "logged_by"]


class DoseStore:
    """File access. Every write goes through a lock."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.folder = hass.config.path(DATA_DIR)
        self.csv_path = os.path.join(self.folder, CSV_FILE)
        self.settings_path = os.path.join(self.folder, SETTINGS_FILE)
        self.entries: list[dict] = []
        self.settings: dict = clean_settings({})
        self.lock = asyncio.Lock()

    async def async_load(self) -> None:
        await self.hass.async_add_executor_job(self._load)

    def _load(self) -> None:
        os.makedirs(self.folder, exist_ok=True)

        entries: list[dict] = []
        if os.path.exists(self.csv_path):
            with open(self.csv_path, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    try:
                        entry = clean_entry(row)
                    except InvalidInput:
                        _LOGGER.warning("Skipping invalid line in %s: %s", self.csv_path, row)
                        continue
                    entry["id"] = (row.get("id") or "").strip() or uuid.uuid4().hex[:12]
                    entry["logged_by"] = (row.get("logged_by") or "").strip()
                    entries.append(entry)
        self.entries = entries

        if os.path.exists(self.settings_path):
            try:
                with open(self.settings_path, encoding="utf-8") as f:
                    self.settings = clean_settings(json.load(f))
            except (OSError, ValueError) as err:
                _LOGGER.error("Could not read %s: %s", self.settings_path, err)

        self._write_all()

    def _write_all(self) -> None:
        tmp = self.csv_path + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, delimiter=";", extrasaction="ignore")
            writer.writeheader()
            for e in sorted(self.entries, key=lambda x: x["taken_at"]):
                writer.writerow(e)
        os.replace(tmp, self.csv_path)

        tmp = self.settings_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.settings_path)

    def snapshot(self) -> dict:
        return {"entries": copy.deepcopy(self.entries), "settings": copy.deepcopy(self.settings)}

    async def async_add(self, data, user: str, reminder: tuple[float, float] | None = None) -> dict:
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
        clean = clean_entry(data)
        async with self.lock:
            for e in self.entries:
                if e["id"] == entry_id:
                    old = dict(e)
                    e.update(clean)
                    # A reminder created with this dose follows its new time (and person/medication).
                    follow_edited_dose(self.settings["reminders"], old, e)
                    break
            else:
                raise KeyError(entry_id)
            ensure_names(self.settings, clean["person"], clean["medication"])
            await self.hass.async_add_executor_job(self._write_all)

    async def async_delete(self, entry_id: str) -> None:
        async with self.lock:
            before = len(self.entries)
            self.entries = [e for e in self.entries if e["id"] != entry_id]
            if len(self.entries) == before:
                raise KeyError(entry_id)
            await self.hass.async_add_executor_job(self._write_all)

    async def async_save_settings(self, raw: dict) -> None:
        clean = clean_settings(raw)
        async with self.lock:
            # Skipped alerts belong to each account and only change through async_set_skip.
            current = {r["id"]: r.get("skips", {}) for r in self.settings.get("reminders", [])}
            for r in clean["reminders"]:
                r["skips"] = dict(current.get(r["id"], {}))
            self.settings = clean
            await self.hass.async_add_executor_job(self._write_all)

    async def async_rename_medication(self, old: str, new: str, merge: bool = False) -> dict:
        """Rename a medication everywhere: settings, reminders and every logged dose.

        If another medication already has the new name, the two are merged only with merge=True:
        the doses and reminders move over and the other medication's limits are kept.
        """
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
                self.settings["medications"] = [m for m in meds if not same(m["name"], old)]
                if not any(same(m["name"], final) for m in self.settings["medications"]):
                    self.settings["medications"].append({"name": final, "min_interval_h": 0, "max_per_day": 0})
                # Keep one "every X hours" reminder per person: the one already on the target.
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

    async def async_set_skip(self, reminder_id: str, user_id: str, when: str | None) -> None:
        """Skip (or, with when=None, restore) one alert of a reminder for one account."""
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
