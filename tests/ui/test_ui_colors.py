import pytest

PRIMARY = "getComputedStyle(el).getPropertyValue('--primary').trim().toUpperCase()"
LOGO = "getComputedStyle(el.shadowRoot.querySelector('.brand svg')).color"


def _pick(p, accent):
    p.click(f'#accentSeg button[data-accent="{accent}"]')
    p.page.wait_for_timeout(150)


def test_default_is_the_theme_color(open_panel):
    p = open_panel("d", 1280, 900)
    assert p.el(PRIMARY) == "#2B59C3"
    p.settings("general")
    assert p.q('#accentSeg button[data-accent="theme"]').get_attribute("aria-pressed") == "true"
    assert p.count("#accentSeg button") == 5


@pytest.mark.parametrize("layout", ["classic", "a", "b", "d"])
@pytest.mark.parametrize("accent,color", [("green", "#1F7A5C"), ("yellow", "#A36B00"), ("red", "#B83227"), ("blue", "#2B59C3")])
def test_color_applies_to_every_theme(open_panel, layout, accent, color):
    p = open_panel(layout, 1280, 900)
    p.settings("general")
    _pick(p, accent)
    assert p.el(PRIMARY) == color
    assert p.js("localStorage.getItem('dosary.accent')") == accent
    assert p.q(f'#accentSeg button[data-accent="{accent}"]').get_attribute("aria-pressed") == "true"


def test_logo_follows_the_color(open_panel):
    p = open_panel("a", 1280, 900)
    p.settings("general")
    _pick(p, "red")
    assert p.el(LOGO) == "rgb(184, 50, 39)"


def test_dark_theme_uses_the_light_variant(open_panel):
    p = open_panel("b", 1280, 900, extra="&dark=1")
    p.settings("general")
    _pick(p, "yellow")
    assert p.el(PRIMARY) == "#F2C14E"


def test_step_by_step_uses_the_dark_variant(open_panel):
    p = open_panel("c", 390, 844)
    p.settings("general")
    _pick(p, "blue")
    assert p.el(PRIMARY) == "#7EA2F2"


def test_back_to_the_theme_color(open_panel):
    p = open_panel("b", 1280, 900)
    p.settings("general")
    _pick(p, "green")
    _pick(p, "theme")
    assert p.el(PRIMARY) == "#3B3486"
    assert not p.el("el.classList.contains('accent')")


def test_choice_is_kept_after_reload_and_layout_change(open_panel):
    p = open_panel("a", 1280, 900)
    p.settings("general")
    _pick(p, "red")
    p.click('#layoutSeg button[data-layout="d"]')
    p.page.wait_for_timeout(150)
    assert p.el(PRIMARY) == "#B83227"
    p.page.reload()
    p.page.wait_for_function("() => { const el = document.querySelector('dosary-panel'); return el && el._built; }")
    assert p.el(PRIMARY) == "#B83227"


def test_color_saved_only_on_this_device(open_panel):
    p = open_panel("a", 1280, 900)
    p.settings("general")
    _pick(p, "blue")
    assert not any(c[1] in ("dosary/settings", "dosary/language") for c in p.writes())
    assert "Color: Blue" in p.toast()


def test_phone_colors_are_a_list(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("general")
    boxes = [b.bounding_box() for b in p.q("#accentSeg button").all()]
    assert len({round(b["x"]) for b in boxes}) == 1 and all(b["height"] >= 44 for b in boxes)
