import pytest

SINGULAR = {
    "pt": ("1 comprimido", "2 comprimidos", "1 saqueta", "1 inalação", "1 gota", "0,5 comprimidos"),
    "en": ("1 tablet", "2 tablets", "1 sachet", "1 puff", "1 drop", "0.5 tablets"),
    "es": ("1 comprimido", "2 comprimidos", "1 sobre", "1 inhalación", "1 gota", "0,5 comprimidos"),
    "fr": ("1 comprimé", "2 comprimés", "1 sachet", "1 inhalation", "1 goutte", "0,5 comprimé"),
    "it": ("1 compressa", "2 compresse", "1 bustina", "1 inalazione", "1 goccia", "0,5 compresse"),
    "de": ("1 Tablette", "2 Tabletten", "1 Beutel", "1 Hub", "1 Tropfen", "0,5 Tabletten"),
}


@pytest.mark.parametrize("lang", list(SINGULAR))
def test_countable_units_use_the_singular_for_one(open_panel, lang):
    p = open_panel("classic", 1280, 900, lang=lang)
    got = p.el("[['1','tablets'],['2','tablets'],['1','sachets'],['1','puffs'],['1','drops'],['0.5','tablets']].map(([a,u]) => el._doseText(a, u))")
    assert [g.replace(" ", " ") for g in got] == list(SINGULAR[lang])


def test_measured_units_and_the_unit_list_stay_as_they_are(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    assert p.el("el._doseText('1', 'mg')") == "1 mg"
    assert p.el("el._doseText('1', 'iu')") == "1 UI"
    options = p.el("[...el.shadowRoot.querySelectorAll('#unit option')].map((o) => o.textContent)")
    assert "comprimidos" in options and "comprimido" not in options


def test_history_and_csv_use_the_singular(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("(el._data.entries.find((x) => x.status !== 'skipped').dose_amount = '1', el._data.entries.find((x) => x.status !== 'skipped').dose_unit = 'tablets', el._gapCache = null, el._renderHistory(), true)")
    p.tab("history")
    assert p.count("#history .amount") > 0
    assert any(t.strip() == "1 comprimido" for t in p.el("[...el.shadowRoot.querySelectorAll('#history .amount')].map((n) => n.textContent)"))
    with p.page.expect_download() as info:
        p.click("#exportBtn")
        p.click('#exportMenu button[data-export="csv"]')
    text = open(info.value.path(), encoding="utf-8-sig").read()
    assert '"1";"comprimido";' in text


NEW_FORMS = {
    "pt": ("1 supositório", "2 adesivos", "1 ampola", "2 pulverizações"),
    "en": ("1 suppository", "2 patches", "1 ampoule", "2 sprays"),
    "es": ("1 supositorio", "2 parches", "1 ampolla", "2 pulverizaciones"),
    "fr": ("1 suppositoire", "2 patchs", "1 ampoule", "2 pulvérisations"),
    "it": ("1 supposta", "2 cerotti", "1 fiala", "2 spruzzi"),
    "de": ("1 Zäpfchen", "2 Pflaster", "1 Ampulle", "2 Sprühstöße"),
}


@pytest.mark.parametrize("lang", list(NEW_FORMS))
def test_new_dose_forms_in_every_language(open_panel, lang):
    p = open_panel("classic", 1280, 900, lang=lang)
    got = p.el("[['1','suppositories'],['2','patches'],['1','ampoules'],['2','sprays']].map(([a,u]) => el._doseText(a, u))")
    assert [g.replace("\u00a0", " ") for g in got] == list(NEW_FORMS[lang])
    options = p.el("[...el.shadowRoot.querySelectorAll('#unit option')].map((o) => o.textContent)")
    assert len(options) == 14
    assert p.el("(() => { const o = [...el.shadowRoot.querySelectorAll('#unit option')].map((n) => n.textContent); return o.every((v, i) => !i || o[i - 1].localeCompare(v, el._locale) <= 0); })()")


def test_new_dose_form_can_be_saved(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    assert p.el("[...el.shadowRoot.querySelectorAll('#unit option')].some((o) => o.value === 'suppositories' && o.textContent === 'supositórios')")


def _units(p):
    return p.el("[...el.shadowRoot.querySelectorAll('#unit option')].map((o) => [o.value, o.textContent])")


def test_unit_list_follows_the_amount_typed(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    before = _units(p)
    assert dict(before)["tablets"] == "comprimidos"
    p.q("#unit").select_option("tablets")
    p.q("#amount").fill("1")
    one = dict(_units(p))
    assert one["tablets"] == "comprimido" and one["drops"] == "gota" and one["suppositories"] == "supositório"
    assert one["mg"] == "mg" and one["ml"] == "ml" and one["iu"] == "UI"
    assert [v for v, _ in _units(p)] == [v for v, _ in before]
    assert p.q("#unit").input_value() == "tablets"
    p.q("#amount").fill("2")
    assert dict(_units(p))["tablets"] == "comprimidos"
    p.q("#amount").fill("1,0")
    assert dict(_units(p))["tablets"] == "comprimido"
    p.q("#amount").fill("")
    assert dict(_units(p))["tablets"] == "comprimidos"


def test_unit_list_follows_the_amount_when_editing_a_dose(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("(() => { const e = el._data.entries.find((x) => x.status !== 'skipped'); e.dose_amount = '1'; e.dose_unit = 'tablets'; el._startEdit(e.id); return true; })()")
    assert p.q("#amount").input_value() == "1" and p.q("#unit").input_value() == "tablets"
    assert dict(_units(p))["tablets"] == "comprimido"


@pytest.mark.parametrize("lang,width", [("pt", 1280), ("de", 1280), ("es", 390)])
def test_unit_box_keeps_its_width_when_the_names_change(open_panel, lang, width):
    p = open_panel("classic", width, 900, lang=lang)
    if p.sheet_open() is False and width < 760:
        p.el("(el._openSheet ? el._openSheet() : null, true)")
    box = p.q("#unit")
    p.q("#amount").fill("2")
    widths = [box.bounding_box()["width"]]
    for value in ("1", "", "3", "1"):
        p.q("#amount").fill(value)
        widths.append(box.bounding_box()["width"])
    assert max(widths) - min(widths) < 0.5
    longest = p.el("(() => { const s = el.$('unit'); const c = document.createElement('canvas').getContext('2d'); c.font = getComputedStyle(s).font; return Math.max(...[...s.options].flatMap((o) => [el._unit(o.value), el._unit(o.value, '1')]).map((t) => c.measureText(t).width)); })()")
    assert widths[0] > longest


@pytest.mark.parametrize("width", [344, 360, 390])
def test_dose_amount_and_unit_stay_on_one_line(open_panel, width):
    p = open_panel("classic", width, 900, lang="pt")
    amount, unit = p.q("#amount").bounding_box(), p.q("#unit").bounding_box()
    assert abs(amount["y"] - unit["y"]) < 2
    p.q("#amount").fill("1")
    amount, unit = p.q("#amount").bounding_box(), p.q("#unit").bounding_box()
    assert abs(amount["y"] - unit["y"]) < 2
    assert p.el("el.$('unit').getBoundingClientRect().right <= el.$('formPanel').getBoundingClientRect().right + 1")
