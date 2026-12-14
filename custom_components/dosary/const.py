import json
from pathlib import Path

MANIFEST = Path(__file__).with_name("manifest.json")


def read_version() -> str:
    try:
        return str(json.loads(MANIFEST.read_text(encoding="utf-8")).get("version", ""))
    except (OSError, ValueError):
        return ""


DOMAIN = "dosary"
NAME = "Dosary"
VERSION = read_version()

PANEL_URL = "dosary"
PANEL_ICON = "mdi:pill"
PANEL_ELEMENT = "dosary-panel"
PANEL_JS = "dosary-panel.js"
STATIC_URL = "/dosary_static"

DATA_DIR = "dosary"
CSV_FILE = "doses.csv"
SETTINGS_FILE = "settings.json"

LANGUAGES = ("de", "en", "es", "fr", "it", "pt")
DEFAULT_LANGUAGE = "en"

EVENT_ALERT = "dosary_alert"
EVENT_UPDATED = "dosary_updated"

CHECK_EVERY_SECONDS = 60
REPEAT_AFTER_MINUTES = 30
