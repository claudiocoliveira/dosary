from __future__ import annotations

from datetime import datetime
from http import HTTPStatus

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN, EVENT_UPDATED, LANGUAGES, VERSION, read_version
from .logic import DATE_FMT, LANGUAGE_CHOICES, InvalidInput, clean_entry, clean_reminder_request, clean_settings, same
from .permissions import clean_permissions, effective, has_admin, settings_change_error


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
    def _adds_names_without_permission(rt, perms: set[str], entry: dict) -> bool:
        if "admin" in perms:
            return False
        settings = rt.store.settings
        new_person = not any(same(entry["person"], p) for p in settings["people"])
        new_medication = not any(same(entry["medication"], m["name"]) for m in settings["medications"])
        return new_person or (new_medication and "meds" not in perms)

    async def _allowed(self, request: web.Request, rt, *need: str):
        user = request.get("hass_user")
        perms = await rt.async_perms(user)
        if need and not perms & set(need):
            return user, perms, self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)
        return user, perms, None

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
        user = request.get("hass_user")
        if not await rt.async_perms(user):
            return self.json(no_access_payload(rt, user))
        return self.json(await full_payload(self.hass, rt, user))


def no_access_payload(rt, user) -> dict:
    """Accounts without any Dosary permission see nobody's medication data."""
    return {"entries": [], "settings": {}, "problems": [], "version": VERSION, "files_version": VERSION, "targets": {}, "profiles": [],
            "me": {"id": user.id if user else "", "perms": [], **_my_language(rt, user)}}


def _my_language(rt, user) -> dict[str, str]:
    value = rt.store.settings.get("user_languages", {}).get(user.id if user else "", {})
    return {"language": value.get("choice", "auto"), "detected": value.get("detected", "")}


async def full_payload(hass: HomeAssistant, rt, user) -> dict:
    accounts: dict[str, str] = {}
    targets = {}
    for service, target in rt.engine.targets().items():
        uid = target["user_id"]
        if uid and uid not in accounts:
            owner = await hass.auth.async_get_user(uid)
            accounts[uid] = owner.name if owner and owner.name else ""
        targets[service] = {"name": target["name"], "account": accounts.get(uid, ""), "user_id": uid}
    perms = await rt.async_perms(user)
    pictures = {
        str(state.attributes.get("user_id")): state.attributes.get("entity_picture") or ""
        for state in hass.states.async_all("person") if state.attributes.get("user_id")
    }
    profiles = sorted(
        ({"id": u.id, "name": u.name or "", "picture": pictures.get(u.id, "")} for u in await rt.async_users()),
        key=lambda x: x["name"].casefold(),
    )
    files_version = await hass.async_add_executor_job(read_version)
    payload = {**rt.store.snapshot(), "problems": rt.store.problems, "version": VERSION, "files_version": files_version, "targets": targets, "profiles": profiles,
               "me": {"id": user.id if user else "", "perms": sorted(perms), **_my_language(rt, user)}}
    if "admin" in perms:
        active = await rt.async_users()
        ids, admins = {u.id for u in active}, {u.id for u in active if u.is_admin}
        stored = rt.store.settings.get("permissions", {})
        payload["users"] = sorted(
            ({"id": u.id, "name": u.name or "", "ha_admin": bool(u.is_admin),
              "perms": sorted(effective(stored, u.id, ids, admins))} for u in active),
            key=lambda x: x["name"].casefold(),
        )
    return payload


class EntriesView(_Base):
    url = "/api/dosary/entries"
    name = "api:dosary:entries"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        user, perms, denied = await self._allowed(request, rt, "log")
        if denied:
            return denied
        body = await self._body(request)
        try:
            reminder = clean_reminder_request(body.get("reminder") if isinstance(body, dict) else None)
            new = clean_entry(body)
            if (reminder and not perms & {"admin", "reminders"}) or self._adds_names_without_permission(rt, perms, new):
                return self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)
            if reminder and any(r["mode"] == "times" and r["enabled"] and same(r["person"], new["person"]) and same(r["medication"], new["medication"])
                                for r in rt.store.settings["reminders"]):
                return self._error(rt, "reminder_fixed_exists", HTTPStatus.CONFLICT)
            entry = await rt.store.async_add(body, user.name if user and user.name else "", reminder)
        except InvalidInput as err:
            return self._error(rt, err.key, HTTPStatus.BAD_REQUEST)
        self.hass.async_create_task(rt.engine.async_clear_for(entry["person"], entry["medication"]))
        return self._ok(rt)


class EntryView(_Base):
    url = "/api/dosary/entries/{entry_id}"
    name = "api:dosary:entry"

    async def _may_change(self, request: web.Request, rt, entry_id: str):
        user, perms, _ = await self._allowed(request, rt)
        if perms & {"history", "admin"}:
            return None
        entry = next((e for e in rt.store.entries if e["id"] == entry_id), None)
        if "log" in perms and entry and user and user.name and entry.get("logged_by") == user.name:
            return None
        return self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)

    async def put(self, request: web.Request, entry_id: str) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        if denied := await self._may_change(request, rt, entry_id):
            return denied
        body = await self._body(request)
        try:
            _, perms, _ = await self._allowed(request, rt)
            if self._adds_names_without_permission(rt, perms, clean_entry(body)):
                return self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)
            await rt.store.async_update(entry_id, body)
        except InvalidInput as err:
            return self._error(rt, err.key, HTTPStatus.BAD_REQUEST)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        entry = next((e for e in rt.store.entries if e["id"] == entry_id), None)
        if entry:
            self.hass.async_create_task(rt.engine.async_clear_for(entry["person"], entry["medication"]))
        return self._ok(rt)

    async def delete(self, request: web.Request, entry_id: str) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        if denied := await self._may_change(request, rt, entry_id):
            return denied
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
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        body = await self._body(request)
        if not isinstance(body, dict):
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        user, perms, _ = await self._allowed(request, rt)
        own = rt.own_services(user.id) if user else set()
        if settings_change_error(rt.store.settings, clean_settings(body), perms, own):
            return self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)
        await rt.store.async_save_settings(body)
        await rt.async_update_panel()
        return self._ok(rt)


class LanguageView(_Base):
    url = "/api/dosary/language"
    name = "api:dosary:language"

    async def put(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        user, _, _ = await self._allowed(request, rt)
        body = await self._body(request)
        if user is None or not isinstance(body, dict) or body.get("language") not in LANGUAGE_CHOICES:
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        detected = str(body.get("detected") or "").split("-")[0].lower()
        await rt.store.async_set_language(user.id, body["language"], detected if detected in LANGUAGES else "")
        self.hass.async_create_task(rt.engine.async_check())
        return self.json(await full_payload(self.hass, rt, user))


class TestView(_Base):
    url = "/api/dosary/test"
    name = "api:dosary:test"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        _, _, denied = await self._allowed(request, rt, "alerts")
        if denied:
            return denied
        t = rt.t
        sent = await rt.engine.async_send(lambda lang: (t(lang, "notifications.test"), [
            {"action": "DOSARY_TEST|taken", "title": t(lang, "notifications.taken_action")},
            {"action": "DOSARY_TEST|skipped", "title": t(lang, "notifications.skip_action")},
        ]), "dosary-test")
        return self.json({"sent_to": sent})


class SkipView(_Base):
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
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        user, _, denied = await self._allowed(request, rt, "alerts")
        if denied:
            return denied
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
    url = "/api/dosary/medications/rename"
    name = "api:dosary:medications:rename"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        _, _, denied = await self._allowed(request, rt, "meds")
        if denied:
            return denied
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


class PersonView(_Base):
    url = "/api/dosary/people/update"
    name = "api:dosary:people:update"

    async def post(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        body = await self._body(request)
        if not isinstance(body, dict) or not body.get("name"):
            return self._error(rt, "bad_request", HTTPStatus.BAD_REQUEST)
        user, perms, _ = await self._allowed(request, rt)
        if "admin" not in perms:
            infos = rt.store.settings.get("person_info", {})
            linked = next((v.get("user_id") for k, v in infos.items() if same(k, str(body["name"]))), "")
            if not user or linked != user.id or "user_id" in body or body.get("merge"):
                return self._error(rt, "forbidden", HTTPStatus.FORBIDDEN)
        def opt(key):
            return None if key not in body or body[key] is None else str(body[key])
        try:
            result = await rt.store.async_update_person(
                str(body["name"]), opt("new_name"), opt("avatar"), opt("user_id"), bool(body.get("merge"))
            )
        except InvalidInput as err:
            status = HTTPStatus.CONFLICT if err.key == "name_taken" else HTTPStatus.BAD_REQUEST
            return self._error(rt, err.key, status)
        except KeyError:
            return self._error(rt, "not_found", HTTPStatus.NOT_FOUND)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        self.hass.async_create_task(rt.engine.async_check())
        return self.json({**rt.store.snapshot(), **result})


class PermissionsView(_Base):
    url = "/api/dosary/permissions"
    name = "api:dosary:permissions"

    async def put(self, request: web.Request) -> web.Response:
        rt = self._runtime()
        if not rt:
            return self._unavailable()
        if rt.store.read_only:
            return self._error(rt, "storage_damaged", HTTPStatus.CONFLICT)
        user, _, denied = await self._allowed(request, rt, "admin")
        if denied:
            return denied
        body = await self._body(request)
        wanted = clean_permissions(body.get("permissions") if isinstance(body, dict) else None)
        users = await rt.async_users()
        active = {u.id for u in users}
        ha_admins = {u.id for u in users if u.is_admin}
        merged = {**rt.store.settings.get("permissions", {}), **{k: v for k, v in wanted.items() if k in active}}
        merged = {k: (["admin"] if "admin" in v else v) for k, v in merged.items()}
        if not has_admin(merged, active, ha_admins):
            return self._error(rt, "last_admin", HTTPStatus.CONFLICT)
        await rt.store.async_set_permissions(merged)
        self.hass.bus.async_fire(EVENT_UPDATED, {})
        return self.json(await full_payload(self.hass, rt, user))


VIEWS = [DataView, EntriesView, EntryView, SettingsView, LanguageView, TestView, SkipView, RenameMedicationView, PersonView, PermissionsView]
