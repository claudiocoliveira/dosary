import types

NAMES = {"e1": "Tom's Pixel"}


def async_get(hass):
    return None


def async_entries_for_config_entry(registry, entry_id):
    return [types.SimpleNamespace(name_by_user=NAMES.get(entry_id), name="iPhone")]
