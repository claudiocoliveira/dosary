"""Objects shared by the API, the alert engine and the sidebar panel."""

from __future__ import annotations

import os

from homeassistant.components import frontend, panel_custom
from homeassistant.core import HomeAssistant

from .alerts import AlertEngine
from .const import NAME, PANEL_ELEMENT, PANEL_ICON, PANEL_JS, PANEL_URL, STATIC_URL, VERSION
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
        await self.engine.async_load()
        mtime = await self.hass.async_add_executor_job(os.path.getmtime, os.path.join(WWW, PANEL_JS))
        self._module_url = f"{STATIC_URL}/{PANEL_JS}?v={VERSION}-{int(mtime)}"
        await self.async_update_panel()

    def language(self) -> str:
        return resolve_language(self.store.settings.get("language"), self.hass.config.language)

    async def async_update_panel(self) -> None:
        """Register the sidebar panel. The sidebar always shows the product name."""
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
