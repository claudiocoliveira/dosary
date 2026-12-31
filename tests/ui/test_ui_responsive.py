import pytest

from dosary.const import LANGUAGES

SCREENS = {"phone": (390, 844), "small": (360, 740), "fold": (344, 882), "tablet": (820, 1180), "pc": (1440, 900)}
LAYOUTS = ["a", "b", "c", "d", "classic"]

PROBLEMS = """() => {
  const root = document.querySelector('dosary-panel').shadowRoot;
  const width = innerWidth;
  const scrollers = [...root.querySelectorAll('.hd-wrap, nav, .sheet')];
  const shown = (el) => !el.closest('[hidden]') && (el.offsetParent !== null || getComputedStyle(el).position === 'fixed');
  const overflow = [...root.querySelectorAll('*')].filter((el) => {
    if (!shown(el) || scrollers.some((s) => s !== el && s.contains(el))) return false;
    const b = el.getBoundingClientRect();
    return b.width && (b.right > width + 1 || b.left < -1);
  }).map((el) => el.id || el.className || el.tagName);
  const clipped = [...root.querySelectorAll('*')].filter((el) => {
    if (!shown(el) || el.children.length) return false;
    const cs = getComputedStyle(el);
    return (cs.overflow === 'hidden' || cs.textOverflow === 'ellipsis') && el.scrollWidth > el.clientWidth + 2;
  }).map((el) => (el.textContent || '').trim());
  const cut = [...root.querySelectorAll('nav button, #setSeg button, #setMenu button, #setBackBtn')].filter((b) => shown(b) && b.scrollWidth > b.clientWidth + 1).map((b) => b.textContent);
  return { page: document.documentElement.scrollWidth > width, overflow, clipped, cut };
}"""


@pytest.mark.parametrize("layout", LAYOUTS)
@pytest.mark.parametrize("screen", list(SCREENS))
def test_fits_the_screen(open_panel, layout, screen):
    p = open_panel(layout, *SCREENS[screen])
    result = p.js(PROBLEMS)
    assert result == {"page": False, "overflow": [], "clipped": [], "cut": []}
    assert p.errors == []


@pytest.mark.parametrize("font", ["", "DejaVu Sans"])
@pytest.mark.parametrize("lang", LANGUAGES)
@pytest.mark.parametrize("layout", ["a", "d"])
def test_every_language_fits_a_small_phone(open_panel, lang, layout, font):
    p = open_panel(layout, 360, 740, lang=lang)
    if font:
        p.js(f"() => document.querySelector('dosary-panel').style.setProperty('--font', '\"{font}\", sans-serif')")
        p.page.wait_for_timeout(100)
    for tab in ("home", "history", "reminders", "settings"):
        p.tab(tab)
        assert p.js(PROBLEMS)["cut"] == [], (lang, tab)
    for sub in ("general", "meds", "people", "users"):
        p.settings(sub)
        result = p.js(PROBLEMS)
        assert result["page"] is False and result["cut"] == [], (lang, sub)
    assert p.errors == []


@pytest.mark.parametrize("dark", ["0", "1"])
def test_dark_and_light_themes_load(open_panel, dark):
    p = open_panel("a", 390, 844, extra=f"&dark={dark}")
    assert p.el("el.classList.contains('dark')") == (dark == "1")


def test_top_bar_adds_no_status_bar_margin_of_its_own(open_panel):
    # Home Assistant (2025.5+) already keeps panels clear of the phone's status bar.
    p = open_panel("a", 390, 844)
    assert p.el("getComputedStyle(el.shadowRoot.querySelector('.bar')).paddingTop") == "0px"
    assert "safe-area-inset-top" not in p.el("[...el.shadowRoot.querySelectorAll('style')].map((s) => s.textContent).join('')")
