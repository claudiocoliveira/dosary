"""Server-side translations, read from the same language files as the panel (www/i18n)."""

from __future__ import annotations

import json
import logging
import os

from .const import DEFAULT_LANGUAGE, LANGUAGES

_LOGGER = logging.getLogger(__name__)

I18N_DIR = os.path.join(os.path.dirname(__file__), "www", "i18n")


def load_languages() -> dict[str, dict]:
    """Blocking: read every language file. Run in the executor."""
    out: dict[str, dict] = {}
    for lang in LANGUAGES:
        path = os.path.join(I18N_DIR, f"{lang}.json")
        try:
            with open(path, encoding="utf-8") as f:
                out[lang] = json.load(f)
        except (OSError, ValueError) as err:
            _LOGGER.error("Could not read %s: %s", path, err)
            out[lang] = {}
    return out


def resolve_language(setting: str | None, ha_language: str | None) -> str:
    """Turn the 'auto' setting into a supported language code."""
    if setting in LANGUAGES:
        return setting
    code = (ha_language or "").split("-")[0].lower()
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


class Translator:
    def __init__(self, languages: dict[str, dict]) -> None:
        self.languages = languages

    def __call__(self, lang: str, key: str, **values) -> str:
        text = self._lookup(lang, key) or self._lookup(DEFAULT_LANGUAGE, key) or key
        for k, v in values.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    def _lookup(self, lang: str, key: str) -> str | None:
        node = self.languages.get(lang, {})
        for part in key.split("."):
            if not isinstance(node, dict):
                return None
            node = node.get(part)
        return node if isinstance(node, str) else None
