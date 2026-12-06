import types


async def _register_panel(*args, **kwargs):
    return None


class _Notifications:
    def __init__(self):
        self.created = []
        self.dismissed = []

    def async_create(self, hass, message, title=None, notification_id=None):
        self.created.append({"message": message, "title": title, "id": notification_id})

    def async_dismiss(self, hass, notification_id):
        self.dismissed.append(notification_id)


frontend = types.SimpleNamespace(async_remove_panel=lambda *a, **k: None)
panel_custom = types.SimpleNamespace(async_register_panel=_register_panel)
persistent_notification = _Notifications()
