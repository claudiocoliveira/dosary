"""Dosary: log who took which medication and when, with reminders, from a sidebar panel."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_interval

from .api import VIEWS
from .const import CHECK_EVERY_SECONDS, DOMAIN, STATIC_URL
from .alerts import NOTIFICATION_ACTION_EVENT
from .runtime import WWW, Runtime


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    flag = f"{DOMAIN}_http_registered"
    if not hass.data.get(flag):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, WWW, cache_headers=False)]
        )
        for view in VIEWS:
            hass.http.register_view(view(hass))
        hass.data[flag] = True

    runtime = Runtime(hass)
    await runtime.async_setup()
    hass.data[DOMAIN] = runtime

    entry.async_on_unload(
        async_track_time_interval(
            hass, runtime.engine.async_check, timedelta(seconds=CHECK_EVERY_SECONDS)
        )
    )
    entry.async_on_unload(
        hass.bus.async_listen(NOTIFICATION_ACTION_EVENT, runtime.engine.async_handle_action)
    )
    hass.async_create_task(runtime.engine.async_check())
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    runtime: Runtime | None = hass.data.pop(DOMAIN, None)
    if runtime:
        runtime.remove_panel()
    return True
