"""Constants for the Dosary integration."""

DOMAIN = "dosary"
NAME = "Dosary"
VERSION = "1.16.0"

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
ALERT_WINDOW_HOURS = 3
FIXED_TIME_TOLERANCE_HOURS = 2
