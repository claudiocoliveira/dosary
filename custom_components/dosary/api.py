"""HTTP API used by the panel (requires a logged-in Home Assistant user)."""

from __future__ import annotations

from datetime import datetime
from http import HTTPStatus

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN, EVENT_UPDATED
from .logic import DATE_FMT, InvalidInput, clean_reminder_request


class _Base(HomeAssistantView):
    requires_auth = True

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    def _runtime(self):
        return self.hass.data.get(DOMAIN)

    def _error(self, rt, key: str, status: HTTPStatus) -> web.Response:
        message = rt.t(rt.language(), f"errors.{key}") if rt else "Dosary is not loaded"
        return self.json_message(message, status)

    def _unavailable(self) -> web.Response:
        return self._error(None, "not_loaded", HTTPStatus.SERVICE_UNAVAILABLE)

    def _ok(self, rt) -> web.Response:
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        self.hass.async_create_task(rt.engine.async_check())
        return self.json(rt.store.snapshot())

    @staticmethod
    async def _body(request: web.Request):
        try:
            return await request.json()
        except ValueError:
            return None


class DataView(_Base):
    url = "/api/dosary/data"
    name = "api:dosary:data"

    async def get(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        return self.json(rt.store.snapshot())


class EntriesView(_Base):
    url = "/api/dosary/entries"
    name = "api:dosary:entries"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        user = request.get("hass_user")
        body = await self._body(request)
        try:
            reminder = clean_reminder_request(body.get("reminder") if isinstance(body, dict) else None)
            entry = await rt.store.async_add(body, user.name if user and user.name else "", reminder)
        except InvalidInput as err:
            return self._error(rt, err.key, HTTPStatus.BAD_REQUEST)
        self.hass.async_create_task(rt.engine.async_clear_for(entry["person"], entry["medication"]))
        return self._ok(rt)


class EntryView(_Base):
    url = "/api/dosary/entries/{entry_id}"
    name = "api:dosary:entry"

    async def put(self, request: web.Request, entry_id: str) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        try:
            await rt.store.async_update(entry_id, await self._body(request))
        except InvalidInput as err:
            return self._error(rt, err.key, HTTPStatus.BAD_REQUEST)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        entry = next((e for e in rt.store.entries if e["id"] == entry_id), None)
        if entry:
            # An alert still showing may be for a time that no longer applies.
            self.hass.async_create_task(rt.engine.async_clear_for(entry["person"], entry["medication"]))
        return self._ok(rt)

    async def delete(self, request: web.Request, entry_id: str) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        try:
            await rt.store.async_delete(entry_id)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        return self._ok(rt)


class SettingsView(_Base):
    url = "/api/dosary/settings"
    name = "api:dosary:settings"

    async def put(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        body = await self._body(request)
        if not isinstance(body, dict):
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        await rt.store.async_save_settings(body)
        await rt.async_update_panel()
        return self._ok(rt)


class TestView(_Base):
    url = "/api/dosary/test"
    name = "api:dosary:test"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        t, lang = rt.t, rt.language()
        actions = [
            {"action": "DOSARY_TEST|taken", "title": t(lang, "notifications.taken_action")},
            {"action": "DOSARY_TEST|skipped", "title": t(lang, "notifications.skip_action")},
        ]
        sent = await rt.engine.async_send(t(lang, "notifications.test"), "dosary-test", actions)
        return self.json({"sent_to": sent})


class SkipView(_Base):
    """Skip the next alert of a reminder only for the account making the request."""

    url = "/api/dosary/reminders/{reminder_id}/skip"
    name = "api:dosary:reminder:skip"

    async def post(self, request: web.Request, reminder_id: str) -> web.Response:
        return await self._set(request, reminder_id, skip=True)

    async def delete(self, request: web.Request, reminder_id: str) -> web.Response:
        return await self._set(request, reminder_id, skip=False)

    async def _set(self, request: web.Request, reminder_id: str, skip: bool) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        user = request.get("hass_user")
        if not user:
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        when = None
        if skip:
            body = await self._body(request)
            when = str(body.get("at") or "") if isinstance(body, dict) else ""
            try:
                datetime.strptime(when, DATE_FMT)
            except ValueError:
                return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        devices = rt.engine.devices_of(user.id)
        if skip and not devices:
            return self._error(rt, "no_devices", HTTPStatus.BAD_REQUEST)
        try:
            await rt.store.async_set_skip(reminder_id, user.id, when)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        return self.json({**rt.store.snapshot(), "account": user.name or "", "devices": devices})


class RenameMedicationView(_Base):
    """Rename a medication in the settings, the reminders and every logged dose."""

    url = "/api/dosary/medications/rename"
    name = "api:dosary:medications:rename"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        body = await self._body(request)
        if not isinstance(body, dict):
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        try:
            result = await rt.store.async_rename_medication(
                str(body.get("from") or ""), str(body.get("to") or ""), bool(body.get("merge"))
            )
        except InvalidInput as err:
            status = HTTPStatus.CONFLICT if err.key == "name_taken" else HTTPStatus.BAD_REQUEST
            return self._error(rt, err.key, status)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        self.hass.async_create_task(rt.engine.async_check())
        return self.json({**rt.store.snapshot(), **result})


VIEWS = [DataView, EntriesView, EntryView, SettingsView, TestView, SkipView, RenameMedicationView]
