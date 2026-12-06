import asyncio
import os
import sys
import types
from datetime import datetime, timedelta, timezone

import pytest

HERE = os.path.dirname(__file__)
sys.path[:0] = [os.path.join(HERE, "stubs"), os.path.join(HERE, "..", "custom_components")]

from homeassistant.components import persistent_notification
from homeassistant.util import dt as dt_util

from dosary import api
from dosary.permissions import initial
from dosary.runtime import Runtime

TZ = timezone(timedelta(hours=0))


def _user(uid, name, admin):
    return types.SimpleNamespace(id=uid, name=name, is_admin=admin, is_active=True, system_generated=False)


USERS = [_user("u1", "Tom", True), _user("u2", "Anna", False), _user("u3", "Mia", False)]


class _Auth:
    async def async_get_users(self):
        return USERS

    async def async_get_user(self, uid):
        return next((u for u in USERS if u.id == uid), None)


class _Entries:
    def async_entries(self, domain):
        return [
            types.SimpleNamespace(entry_id="e1", title="Pixel", data={"device_name": "Pixel 8", "user_id": "u1", "os_name": "Android"}),
            types.SimpleNamespace(entry_id="e2", title="iPhone", data={"device_name": "iPhone", "user_id": "u2", "os_name": "iOS"}),
        ]


class _Services:
    def __init__(self):
        self.calls = []
        self.available = {"mobile_app_pixel_8", "mobile_app_iphone", "sms"}

    def has_service(self, domain, service):
        return service in self.available

    async def async_call(self, domain, service, data, blocking=False):
        self.calls.append((domain, service, data))


class _Bus:
    def __init__(self):
        self.events = []
        self.listeners = []

    def async_fire(self, event, data=None):
        self.events.append((event, data or {}))

    def async_listen(self, event, callback):
        self.listeners.append((event, callback))
        return lambda: None


class Harness:
    def __init__(self, tmp_path, real_engine=False):
        loop = asyncio.new_event_loop()
        self.loop = loop
        self.services = _Services()
        self.bus = _Bus()
        self.hass = types.SimpleNamespace(
            config=types.SimpleNamespace(path=lambda *p: os.path.join(str(tmp_path), *p), language="en", time_zone="UTC"),
            async_add_executor_job=lambda f, *a: loop.run_in_executor(None, f, *a),
            auth=_Auth(),
            bus=self.bus,
            config_entries=_Entries(),
            services=self.services,
            states=types.SimpleNamespace(async_all=lambda domain=None: [
                types.SimpleNamespace(attributes={"user_id": "u1", "entity_picture": "/api/image/serve/tom/512x512"}),
                types.SimpleNamespace(attributes={"user_id": "u2"}),
            ]),
            data={},
            async_create_task=lambda c: loop.create_task(c),
        )
        self.rt = Runtime(self.hass)
        self.rt.t = lambda lang, key, **k: key + (":" + ",".join(f"{a}={b}" for a, b in sorted(k.items())) if k else "")

        async def nop(*a, **k):
            return []

        self.rt.async_update_panel = nop
        if not real_engine:
            self.rt.engine.async_check = nop
            self.rt.engine.async_clear_for = nop
            self.rt.engine.async_send = nop
        self.run(self.rt.store.async_load())
        self.run(self.rt.store.async_set_permissions(initial([(u.id, u.is_admin) for u in USERS])))
        self.hass.data["dosary"] = self.rt
        persistent_notification.created.clear()
        persistent_notification.dismissed.clear()

    def run(self, coro):
        return self.loop.run_until_complete(coro)

    def call(self, view, method, user, body=None, *args):
        class _Request(dict):
            async def json(self):
                if isinstance(body, Exception):
                    raise body
                return body

        request = _Request(hass_user=user)
        resp = self.run(getattr(view(self.hass), method)(request, *args))
        return resp.status, resp.body


def at(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)


@pytest.fixture
def ha(tmp_path):
    h = Harness(tmp_path)
    yield h
    h.loop.close()


@pytest.fixture
def engine_ha(tmp_path):
    h = Harness(tmp_path, real_engine=True)
    yield h
    dt_util.set_now(None)
    h.loop.close()


@pytest.fixture
def users():
    return {u.name: u for u in USERS}


@pytest.fixture
def views():
    return api
