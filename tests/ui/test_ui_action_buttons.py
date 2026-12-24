import pytest

LANGS = ["pt", "en", "es", "fr", "it", "de"]
CHECK = """(() => {
  const out = [];
  for (const b of el.shadowRoot.querySelectorAll('.pill-btn, .ibtn')) {
    const r = b.getBoundingClientRect();
    if (!r.width) continue;
    const box = b.closest('.panel, .rem, .med-item, .dose, .ha-line, li') || el;
    const c = box.getBoundingClientRect();
    const span = b.querySelector('span');
    const lines = span ? Math.round(span.getBoundingClientRect().height / parseFloat(getComputedStyle(span).lineHeight || 17)) : 1;
    out.push({ text: b.textContent.trim() || b.getAttribute('aria-label'), h: r.height, lines, out: r.right > c.right + 1 || r.left < c.left - 1 || r.right > innerWidth });
  }
  return out;
})()"""


def _check(p, where):
    items = p.el(CHECK)
    assert items, where
    for it in items:
        assert it["h"] <= 40 and it["lines"] <= 1, (where, it)
        assert not it["out"], (where, it)


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("width", [320, 390, 1280])
def test_action_buttons_stay_on_one_line_in_every_language(open_panel, lang, width):
    p = open_panel("classic", width, 1200, lang=lang)
    if width >= 600:
        _check(p, "today")
    p.tab("reminders")
    _check(p, "reminders")
    p.settings("meds")
    p.q("#medSettings button[data-medopen]").first.click()
    _check(p, "medications")
    p.settings("people")
    p.q("[data-personopen]").first.click()
    _check(p, "people")


@pytest.mark.parametrize("lang", LANGS)
def test_today_list_icons_on_a_phone(open_panel, lang):
    p = open_panel("classic", 320, 1400, lang=lang)
    _check(p, "today")
    a = open_panel("a", 320, 1400, lang=lang)
    _check(a, "timeline")


def test_icon_buttons_have_a_name_and_a_tooltip(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    edit, delete = p.q("#todayList .ibtn").nth(0), p.q("#todayList .ibtn").nth(1)
    assert edit.get_attribute("aria-label") == "Editar" and delete.get_attribute("aria-label") == "Apagar"
    edit.hover()
    assert p.q("#tip").text_content() == "Editar"
    p.tab("reminders")
    pills = p.q("#reminders .rem").first.locator(".pill-btn")
    assert [b.text_content().strip() for b in pills.all()] == ["Ignorar Próximo Aviso", "Editar", "Apagar"]
    assert pills.nth(2).get_attribute("class") == "pill-btn danger need-reminders"
    assert all(b.locator("svg").count() == 1 for b in pills.all())
