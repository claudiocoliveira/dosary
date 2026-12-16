import glob
import json
import os
import re

import pytest

from dosary.const import LANGUAGES
from dosary.i18n import Translator, load_languages, resolve_language

ROOT = os.path.join(os.path.dirname(__file__), "..", "custom_components", "dosary")
PANEL = open(os.path.join(ROOT, "www", "dosary-panel.js"), encoding="utf-8").read()
PYTHON = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(ROOT, "*.py")))
DYNAMIC = ("csv.", "help.", "units.", "units_one.", "reminders.ord_", "reminders.unit_", "layout.home_", "layout.name_", "layout.color_")


def flat(node, prefix=""):
    out = {}
    for key, value in node.items():
        if isinstance(value, dict):
            out.update(flat(value, f"{prefix}{key}."))
        else:
            out[f"{prefix}{key}"] = value
    return out


FILES = {lang: flat(json.load(open(os.path.join(ROOT, "www", "i18n", f"{lang}.json"), encoding="utf-8"))) for lang in LANGUAGES}
EN = FILES["en"]


@pytest.mark.parametrize("lang", LANGUAGES)
def test_same_keys_as_english(lang):
    assert set(FILES[lang]) == set(EN)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_placeholders_match_english(lang):
    wrong = [k for k in EN if set(re.findall(r"\{\w+\}", EN[k])) != set(re.findall(r"\{\w+\}", FILES[lang][k]))]
    assert wrong == []


@pytest.mark.parametrize("lang", LANGUAGES)
def test_no_empty_text(lang):
    assert [k for k, v in FILES[lang].items() if not str(v).strip()] == []


def test_every_key_used_by_the_page_exists():
    used = set(re.findall(r"""\bt\(\s*["']([a-z_]+\.[a-z0-9_.]+)["']""", PANEL))
    assert sorted(used - set(EN)) == []


def test_no_unused_keys():
    quoted = set(re.findall(r"""["']([a-z_]+\.[a-z0-9_]+)["']""", PANEL + PYTHON))
    errors = {f"errors.{k}" for k in re.findall(r"""(?:_error\((?:rt|None),\s*|InvalidInput\()["']([a-z_]+)["']""", PYTHON)}
    unused = [k for k in EN if k not in quoted and k not in errors and not k.startswith(DYNAMIC)]
    assert unused == []


def test_config_flow_translations_have_the_same_keys():
    def keys(node, prefix=""):
        out = set()
        for key, value in node.items():
            out |= keys(value, f"{prefix}{key}.") if isinstance(value, dict) else {f"{prefix}{key}"}
        return out

    base = keys(json.load(open(os.path.join(ROOT, "strings.json"), encoding="utf-8")))
    for lang in LANGUAGES:
        assert keys(json.load(open(os.path.join(ROOT, "translations", f"{lang}.json"), encoding="utf-8"))) == base


def test_languages_are_listed_everywhere():
    assert re.search(r"const LANGUAGES = \[([^\]]+)\]", PANEL).group(1).replace('"', "").replace(" ", "").split(",") == list(LANGUAGES)


def test_server_translator():
    t = Translator(load_languages())
    assert t("pt", "dialog.cancel") == FILES["pt"]["dialog.cancel"]
    assert t("xx", "dialog.cancel") == EN["dialog.cancel"]
    assert t("en", "no.such.key") == "no.such.key"
    assert "Anna" in t("en", "notifications.due", person="Anna", medication="A", time="08:00")


@pytest.mark.parametrize("setting,ha,expected", [
    ("pt", "en", "pt"), ("auto", "de-CH", "de"), ("auto", "nl", "en"), (None, None, "en"),
])
def test_language_choice(setting, ha, expected):
    assert resolve_language(setting, ha) == expected


def test_every_color_has_a_name():
    page = open(os.path.join(os.path.dirname(__file__), "..", "custom_components", "dosary", "www", "dosary-panel.js"), encoding="utf-8").read()
    accents = re.findall(r'"(\w+)"', re.search(r"const ACCENTS = \[(.*?)\]", page).group(1))
    assert accents == ["theme", "green", "yellow", "red", "blue"]
    for a in accents:
        assert f"layout.color_{a}" in EN
