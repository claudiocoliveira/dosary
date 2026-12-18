from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Callable

from homeassistant.components import persistent_notification
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from .const import (
    DOMAIN,
    EVENT_ALERT,
    EVENT_UPDATED,
    NAME,
    PANEL_URL,
    REPEAT_AFTER_MINUTES,
)
from .logic import DATE_FMT, doses_for, pending_alerts, same, window_hours

if TYPE_CHECKING:
    from .runtime import Runtime

_LOGGER = logging.getLogger(__name__)

ACTION_TAKEN = "DOSARY_TAKEN"
ACTION_SKIPPED = "DOSARY_SKIPPED"
ACTION_TEST = "DOSARY_TEST"
SPEAK_STREAM = "alarm_stream_max"
NOTIFICATION_ACTION_EVENT = "mobile_app_notification_action"
ACTION_MAX_AGE_DAYS = 2


def reminder_tag(reminder_id: str) -> str:
    return f"dosary-{reminder_id}"


class AlertEngine:
    def __init__(self, hass: HomeAssistant, runtime: Runtime) -> None:
        self.hass = hass
        self.runtime = runtime
        self._sent: set[str] = set()
        self._state = Store(hass, 1, f"{DOMAIN}.alerts_sent")

    async def async_load(self) -> None:
        data = await self._state.async_load() or {}
        self._sent = set(data.get("sent", []))

    def _save(self) -> None:
        self._state.async_delay_save(lambda: {"sent": sorted(self._sent)}, 5)

    def _prune(self, now: datetime) -> None:
        limit = now - timedelta(days=2)
        keep = set()
        for key in self._sent:
            try:
                due = datetime.fromisoformat(key.split("|")[1])
            except (IndexError, ValueError):
                continue
            if due >= limit:
                keep.add(key)
        self._sent = keep

    async def async_check(self, _now=None) -> None:
        now = dt_util.now()
        tz = dt_util.get_default_time_zone()
        store = self.runtime.store
        changed = False

        for r in store.settings["reminders"]:
            doses = doses_for(store.entries, r["person"], r["medication"], tz, include_skipped=True)
            for due, stage in pending_alerts(
                r, doses, now, store.settings["timing"], REPEAT_AFTER_MINUTES
            ):
                key = f"{r['id']}|{due.isoformat()}|{stage}"
                if key in self._sent:
                    continue
                self._sent.add(key)
                changed = True
                await self._alert(r, due, stage)

        if changed:
            self._prune(now)
            self._save()

    async def _alert(self, r: dict, due: datetime, stage: int) -> None:
        t = self.runtime.t
        values = {"person": r["person"], "medication": r["medication"], "time": due.strftime("%H:%M")}
        key = "notifications.due" if stage == 0 else "notifications.overdue"
        message = t(self.runtime.language(), key, **values)

        self.hass.bus.async_fire(EVENT_ALERT, {
            "person": r["person"],
            "medication": r["medication"],
            "due": due.isoformat(),
            "kind": "due" if stage == 0 else "overdue",
            "message": message,
            "reminder_id": r["id"],
        })
        stamp = f"{r['id']}|{int(due.timestamp())}"

        def render(lang: str) -> tuple[str, list[dict]]:
            return t(lang, key, **values), [
                {"action": f"{ACTION_TAKEN}|{stamp}", "title": t(lang, "notifications.taken_action")},
                {"action": f"{ACTION_SKIPPED}|{stamp}", "title": t(lang, "notifications.skip_action")},
            ]

        skipped_by = {uid for uid, when in r.get("skips", {}).items() if when == due.strftime(DATE_FMT)}
        await self.async_send(render, reminder_tag(r["id"]), skip_users=skipped_by)

    def _mobile_targets(self) -> list[str]:
        return [
            s for s in self.runtime.store.settings["notify"]
            if s.startswith("mobile_app_") and self.hass.services.has_service("notify", s)
        ]

    def phones(self) -> dict[str, dict[str, str]]:
        registry = dr.async_get(self.hass)
        out: dict[str, dict[str, str]] = {}
        for entry in self.hass.config_entries.async_entries("mobile_app"):
            raw = entry.data.get("device_name") or entry.title or ""
            device = next(iter(dr.async_entries_for_config_entry(registry, entry.entry_id)), None)
            out[f"mobile_app_{slugify(raw)}"] = {
                "name": (device and (device.name_by_user or device.name)) or raw,
                "user_id": str(entry.data.get("user_id") or ""),
                "os": str(entry.data.get("os_name", "")).lower(),
            }
        return out

    def targets(self) -> dict[str, dict[str, str]]:
        return {s: {"name": p["name"], "user_id": p["user_id"]} for s, p in self.phones().items()}

    def devices_of(self, user_id: str) -> list[str]:
        chosen = set(self.runtime.store.settings["notify"])
        return sorted(p["name"] for s, p in self.phones().items() if p["user_id"] == user_id and s in chosen)

    async def async_send(
        self,
        render: Callable[[str], tuple[str, list[dict] | None]],
        tag: str,
        speak: bool = True,
        skip_users: set[str] | None = None,
    ) -> list[str]:
        settings = self.runtime.store.settings
        title = NAME
        alarm = settings.get("alarm_mode", True)
        phones = self.phones()
        skipped = False
        sent: list[str] = []
        for service in settings["notify"]:
            if skip_users and phones.get(service, {}).get("user_id") in skip_users:
                skipped = True
                continue
            if not self.hass.services.has_service("notify", service):
                _LOGGER.warning("Service notify.%s does not exist", service)
                continue
            owner = phones.get(service, {}).get("user_id", "")
            lang = self.runtime.language_of(owner) if owner else self.runtime.language()
            message, actions = render(lang)
            data = {"title": title, "message": message}
            if service.startswith("mobile_app_"):
                sound = settings.get("ios_sound") or "default"
                data["data"] = {
                    "tag": tag,
                    "url": f"/{PANEL_URL}",
                    "clickAction": f"/{PANEL_URL}",
                    "ttl": 0,
                    "priority": "high",
                    "importance": "high",
                    "visibility": "public",
                    "channel": title,
                    "push": {
                        "sound": {"name": sound, "critical": 1, "volume": 1.0} if alarm else sound,
                        "interruption-level": "critical" if alarm else "time-sensitive",
                    },
                }
                if actions:
                    data["data"]["actions"] = actions
            try:
                await self.hass.services.async_call("notify", service, data, blocking=False)
                sent.append(service)
            except Exception as err:
                _LOGGER.error("Failed to notify via notify.%s: %s", service, err)
                continue
            if alarm and speak and phones.get(service, {}).get("os") == "android":
                try:
                    await self.hass.services.async_call("notify", service, {
                        "message": "TTS",
                        "data": {
                            "tts_text": message,
                            "media_stream": SPEAK_STREAM,
                            "ttl": 0,
                            "priority": "high",
                        },
                    }, blocking=False)
                except Exception as err:
                    _LOGGER.error("Failed to speak via notify.%s: %s", service, err)

        if not sent and not skipped:
            persistent_notification.async_create(
                self.hass, render(self.runtime.language())[0], title=title, notification_id=tag.replace("-", "_")
            )
        return sent

    async def async_clear_for(self, person: str, medication: str) -> None:
        for r in self.runtime.store.settings["reminders"]:
            if same(r["person"], person) and same(r["medication"], medication):
                await self._clear(reminder_tag(r["id"]))

    async def _clear(self, tag: str) -> None:
        for service in self._mobile_targets():
            try:
                await self.hass.services.async_call(
                    "notify", service, {"message": "clear_notification", "data": {"tag": tag}}, blocking=False
                )
            except Exception as err:
                _LOGGER.debug("Could not clear notification on notify.%s: %s", service, err)
        persistent_notification.async_dismiss(self.hass, tag.replace("-", "_"))

    async def async_handle_action(self, event: Event) -> None:
        action = str(event.data.get("action", ""))
        if action.startswith(f"{ACTION_TEST}|"):
            t = self.runtime.t
            key = "notifications.taken_action" if action.endswith("|taken") else "notifications.skip_action"
            await self.async_send(
                lambda lang: (t(lang, "notifications.test_pressed", button=t(lang, key)), None), "dosary-test", speak=False
            )
            return
        if not action.startswith((f"{ACTION_TAKEN}|", f"{ACTION_SKIPPED}|")):
            return
        try:
            kind, reminder_id, due_ts = action.split("|")
            due = datetime.fromtimestamp(int(due_ts), dt_util.get_default_time_zone())
        except (ValueError, OverflowError, OSError):
            return
        now = dt_util.now()
        if not now - timedelta(days=ACTION_MAX_AGE_DAYS) <= due <= now + timedelta(minutes=5):
            _LOGGER.warning("Ignoring notification action for %s: the time is not a recent alert", reminder_id)
            return

        store = self.runtime.store
        reminder = next((r for r in store.settings["reminders"] if r["id"] == reminder_id), None)
        if not reminder:
            return

        tz = dt_util.get_default_time_zone()
        doses = doses_for(store.entries, reminder["person"], reminder["medication"], tz, include_skipped=True)
        since = due - timedelta(hours=window_hours(reminder, store.settings["timing"]))
        if any(d >= since for d in doses):
            await self._clear(reminder_tag(reminder_id))
            return

        user_name = ""
        user_id = event.context.user_id if event.context else None
        if user_id:
            user = await self.hass.auth.async_get_user(user_id)
            if user and user.name:
                user_name = user.name

        if kind == ACTION_SKIPPED:
            entry = {
                "person": reminder["person"],
                "medication": reminder["medication"],
                "taken_at": due.strftime(DATE_FMT),
                "status": "skipped",
            }
        else:
            last = next(
                (e for e in sorted(store.entries, key=lambda x: x["taken_at"], reverse=True)
                 if e.get("dose_amount") and same(e["person"], reminder["person"])
                 and same(e["medication"], reminder["medication"])),
                None,
            )
            entry = {
                "person": reminder["person"],
                "medication": reminder["medication"],
                "taken_at": dt_util.now().strftime(DATE_FMT),
                "dose_amount": last["dose_amount"] if last else "",
                "dose_unit": last["dose_unit"] if last else "",
            }
        if store.read_only:
            _LOGGER.error("Dose from notification not saved: Dosary is read-only until its data files are fixed")
            persistent_notification.async_create(
                self.hass, self.runtime.t(self.runtime.language(), "errors.storage_damaged"), "Dosary", "dosary_storage_damaged"
            )
            return
        await store.async_add(entry, user_name)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        await self._clear(reminder_tag(reminder_id))
