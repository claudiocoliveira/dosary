from __future__ import annotations

import os

from homeassistant.components import frontend, panel_custom
from homeassistant.components import persistent_notification
from homeassistant.core import HomeAssistant

from .alerts import AlertEngine
from .const import NAME, PANEL_ELEMENT, PANEL_ICON, PANEL_JS, PANEL_URL, STATIC_URL, VERSION
from .permissions import effective, initial
from .i18n import Translator, load_languages, resolve_language
from .store import DoseStore

WWW = os.path.join(os.path.dirname(__file__), "www")


class Runtime:
    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.store = DoseStore(hass)
        self.t = Translator({})
        self.engine = AlertEngine(hass, self)
        self._panel_title: str | None = None
        self._module_url = ""

    async def async_setup(self) -> None:
        self.t = Translator(await self.hass.async_add_executor_job(load_languages))
        await self.store.async_load()
        if self.store.needs_permissions and not self.store.read_only:
            users = await self.async_users()
            await self.store.async_set_permissions(initial([(u.id, u.is_admin) for u in users]))
        if self.store.read_only:
            self._notify_problems()
        await self.engine.async_load()
        mtime = await self.hass.async_add_executor_job(os.path.getmtime, os.path.join(WWW, PANEL_JS))
        self._module_url = f"{STATIC_URL}/{PANEL_JS}?v={VERSION}-{int(mtime)}"
        await self.async_update_panel()

    def _notify_problems(self) -> None:
        lang = self.language()
        lines = []
        for p in self.store.problems:
            key = "storage.lines" if p["kind"] == "lines" else "storage.unreadable"
            lines.append(self.t(lang, key, file=p["file"], count=p["count"], lines=", ".join(map(str, p["lines"])), backup=p["backup"]))
        message = "\n\n".join([self.t(lang, "storage.intro"), *lines, self.t(lang, "storage.fix")])
        persistent_notification.async_create(self.hass, message, "Dosary", "dosary_storage_damaged")

    async def async_users(self) -> list:
        return [u for u in await self.hass.auth.async_get_users() if u.is_active and not u.system_generated]

    async def async_perms(self, user) -> set[str]:
        if user is None:
            return set()
        users = await self.async_users()
        return effective(
            self.store.settings.get("permissions", {}), user.id,
            {u.id for u in users}, {u.id for u in users if u.is_admin},
        )

    def own_services(self, user_id: str) -> set[str]:
        return {s for s, t in self.engine.targets().items() if t["user_id"] == user_id}

    def language(self) -> str:
        return resolve_language(None, self.hass.config.language)

    def language_of(self, user_id: str) -> str:
        value = self.store.settings.get("user_languages", {}).get(user_id or "", {})
        choice = value.get("choice", "auto")
        if choice != "auto":
            return resolve_language(choice, None)
        return resolve_language(None, value.get("detected") or self.hass.config.language)

    async def async_update_panel(self) -> None:
        title = NAME
        if title == self._panel_title:
            return
        if self._panel_title is not None:
            frontend.async_remove_panel(self.hass, PANEL_URL, warn_if_unknown=False)
        await panel_custom.async_register_panel(
            self.hass,
            frontend_url_path=PANEL_URL,
            webcomponent_name=PANEL_ELEMENT,
            sidebar_title=title,
            sidebar_icon=PANEL_ICON,
            module_url=self._module_url,
            require_admin=False,
            config={},
        )
        self._panel_title = title

    def remove_panel(self) -> None:
        if self._panel_title is not None:
            frontend.async_remove_panel(self.hass, PANEL_URL, warn_if_unknown=False)
            self._panel_title = None
