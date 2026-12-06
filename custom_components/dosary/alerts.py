"""Checks reminders every minute, sends alerts and handles the "Taken" button on them."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from homeassistant.components import persistent_notification
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from .const import (
    ALERT_WINDOW_HOURS,
    DOMAIN,
    EVENT_ALERT,
    EVENT_UPDATED,
    FIXED_TIME_TOLERANCE_HOURS,
    NAME,
    PANEL_URL,
    REPEAT_AFTER_MINUTES,
)
from .logic import DATE_FMT, doses_for, pending_alerts, same

if TYPE_CHECKING:
    from .runtime import Runtime

_LOGGER = logging.getLogger(__name__)

ACTION_TAKEN = "DOSARY_TAKEN"
ACTION_SKIPPED = "DOSARY_SKIPPED"
ACTION_TEST = "DOSARY_TEST"
SPEAK_STREAM = "alarm_stream_max"
NOTIFICATION_ACTION_EVENT = "mobile_app_notification_action"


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
                r, doses, now, ALERT_WINDOW_HOURS, FIXED_TIME_TOLERANCE_HOURS, REPEAT_AFTER_MINUTES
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
        t, lang = self.runtime.t, self.runtime.language()
        values = {"person": r["person"], "medication": r["medication"], "time": due.strftime("%H:%M")}
        message = t(lang, "notifications.due" if stage == 0 else "notifications.overdue", **values)

        self.hass.bus.async_fire(EVENT_ALERT, {
            "person": r["person"],
            "medication": r["medication"],
            "due": due.isoformat(),
            "kind": "due" if stage == 0 else "overdue",
            "message": message,
            "reminder_id": r["id"],
        })
        stamp = f"{r['id']}|{int(due.timestamp())}"
        actions = [
            {"action": f"{ACTION_TAKEN}|{stamp}", "title": t(lang, "notifications.taken_action")},
            {"action": f"{ACTION_SKIPPED}|{stamp}", "title": t(lang, "notifications.skip_action")},
        ]
        skipped_by = {uid for uid, when in r.get("skips", {}).items() if when == due.strftime(DATE_FMT)}
        await self.async_send(message, reminder_tag(r["id"]), actions, skip_users=skipped_by)

    def _mobile_targets(self) -> list[str]:
        return [
            s for s in self.runtime.store.settings["notify"]
            if s.startswith("mobile_app_") and self.hass.services.has_service("notify", s)
        ]

    def _owners(self) -> dict[str, str]:
        """notify service name -> id of the Home Assistant account that owns that phone."""
        return {
            f"mobile_app_{slugify(e.data.get('device_name') or e.title or '')}": str(e.data.get("user_id") or "")
            for e in self.hass.config_entries.async_entries("mobile_app")
        }

    def devices_of(self, user_id: str) -> list[str]:
        """Names of the phones of one account that receive Dosary alerts."""
        targets = set(self.runtime.store.settings["notify"])
        return sorted(
            (e.data.get("device_name") or e.title or "")
            for e in self.hass.config_entries.async_entries("mobile_app")
            if str(e.data.get("user_id") or "") == user_id
            and f"mobile_app_{slugify(e.data.get('device_name') or e.title or '')}" in targets
        )

    def _platforms(self) -> dict[str, str]:
        """notify service name -> operating system of that phone ("android" / "ios")."""
        out: dict[str, str] = {}
        for entry in self.hass.config_entries.async_entries("mobile_app"):
            name = entry.data.get("device_name") or entry.title or ""
            out[f"mobile_app_{slugify(name)}"] = str(entry.data.get("os_name", "")).lower()
        return out

    async def async_send(
        self,
        message: str,
        tag: str,
        actions: list[dict] | None = None,
        speak: bool = True,
        skip_users: set[str] | None = None,
    ) -> list[str]:
        settings = self.runtime.store.settings
        title = NAME
        alarm = settings.get("alarm_mode", True)
        platforms = self._platforms() if alarm and speak else {}
        owners = self._owners() if skip_users else {}
        skipped = False
        sent: list[str] = []
        for service in settings["notify"]:
            if skip_users and owners.get(service) in skip_users:
                skipped = True  # this account chose to skip this alert
                continue
            if not self.hass.services.has_service("notify", service):
                _LOGGER.warning("Service notify.%s does not exist", service)
                continue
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
                    # iPhone: critical alerts ring through mute and Do Not Disturb.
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
            except Exception as err:  # noqa: BLE001
                _LOGGER.error("Failed to notify via notify.%s: %s", service, err)
                continue
            if platforms.get(service) == "android":
                # Android: read the alert aloud on the alarm stream at full volume. Unlike the
                # alarm_stream notification channel, this also sounds on Samsung phones set to
                # vibrate, and the notification itself keeps its own "Dosary" sound.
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
                except Exception as err:  # noqa: BLE001
                    _LOGGER.error("Failed to speak via notify.%s: %s", service, err)

        if not sent and not skipped:
            persistent_notification.async_create(
                self.hass, message, title=title, notification_id=tag.replace("-", "_")
            )
        return sent

    async def async_clear_for(self, person: str, medication: str) -> None:
        """A dose was logged: remove the reminder notifications still showing for it."""
        for r in self.runtime.store.settings["reminders"]:
            if same(r["person"], person) and same(r["medication"], medication):
                await self._clear(reminder_tag(r["id"]))

    async def _clear(self, tag: str) -> None:
        for service in self._mobile_targets():
            try:
                await self.hass.services.async_call(
                    "notify", service, {"message": "clear_notification", "data": {"tag": tag}}, blocking=False
                )
            except Exception as err:  # noqa: BLE001
                _LOGGER.debug("Could not clear notification on notify.%s: %s", service, err)
        persistent_notification.async_dismiss(self.hass, tag.replace("-", "_"))

    async def async_handle_action(self, event: Event) -> None:
        """A button was pressed on an alert: log the dose as taken now, or as not taken."""
        action = str(event.data.get("action", ""))
        if action.startswith(f"{ACTION_TEST}|"):
            t, lang = self.runtime.t, self.runtime.language()
            key = "notifications.taken_action" if action.endswith("|taken") else "notifications.skip_action"
            await self.async_send(t(lang, "notifications.test_pressed", button=t(lang, key)), "dosary-test", speak=False)
            return
        if not action.startswith((f"{ACTION_TAKEN}|", f"{ACTION_SKIPPED}|")):
            return
        try:
            kind, reminder_id, due_ts = action.split("|")
            due = datetime.fromtimestamp(int(due_ts), dt_util.get_default_time_zone())
        except ValueError:
            return

        store = self.runtime.store
        reminder = next((r for r in store.settings["reminders"] if r["id"] == reminder_id), None)
        if not reminder:
            return

        tz = dt_util.get_default_time_zone()
        doses = doses_for(store.entries, reminder["person"], reminder["medication"], tz, include_skipped=True)
        since = due - timedelta(hours=FIXED_TIME_TOLERANCE_HOURS)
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
        await store.async_add(entry, user_name)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        await self._clear(reminder_tag(reminder_id))
