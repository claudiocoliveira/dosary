SETUP = """(() => { const m = el._settings.medications.find((x) => x.name === 'Vitamin D');
  m.notes = 'Agitar antes. Dar com um pouco de água.'; m.posology = [{ person: 'Anna', amount: '9', unit: 'drops' }]; el._render(); return true; })()"""


def _meds(p, wide=True):
    p.tab("settings")
    p.click('#setSeg button[data-sub="meds"]' if wide else '#setMenu button[data-sub="meds"]')


def _saved_med(p, name="Vitamin D"):
    p.page.wait_for_timeout(300)
    return next(m for m in p.last()[2]["medications"] if m["name"] == name)


def test_notes_are_saved(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _meds(p)
    p.click('button[data-medopen="Vitamin D"]')
    notes = p.q('textarea[data-mednotes="Vitamin D"]')
    notes.fill("Agitar antes")
    notes.blur()
    assert _saved_med(p)["notes"] == "Agitar antes"


def test_posology_rows_use_the_people_list(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(SETUP)
    _meds(p)
    p.click('button[data-medopen="Vitamin D"]')
    box = '.posology[data-posmed="Vitamin D"]'
    assert p.q(f"{box} .pos-label").text_content() == "Posologia"
    assert p.q(f'{box} .pos-row [data-pos-k="person"]').first.input_value() == "Anna"
    p.click(f"{box} [data-pos-add]")
    new = p.q(f"{box} .pos-row").nth(1)
    options = new.locator('[data-pos-k="person"] option:not([disabled])').all_text_contents()
    assert options == sorted(options) and "Anna" not in options and options == ["Mia", "Tom"]
    writes = len(p.writes())
    new.locator('[data-pos-k="person"]').select_option("Tom")
    assert len(p.writes()) == writes
    new = p.q(f"{box} .pos-row").nth(1)
    new.locator('[data-pos-k="amount"]').fill("12")
    new.locator('[data-pos-k="amount"]').blur()
    rows = _saved_med(p)["posology"]
    assert {(r["person"], r["amount"], r["unit"]) for r in rows} == {("Anna", "9", "drops"), ("Tom", "12", "drops")}
    p.click(f'{box} [data-pos-rm="0"]')
    assert [r["person"] for r in _saved_med(p)["posology"]] == ["Tom"]


def test_add_medication_with_notes_and_posology(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _meds(p)
    p.q("#addMedName").fill("Gotas")
    p.q("#addMedNotes").fill("Em jejum")
    p.click("#addMedPosology [data-pos-add]")
    row = p.q("#addMedPosology .pos-row").first
    row.locator('[data-pos-k="person"]').select_option("Mia")
    p.q("#addMedPosology .pos-row").first.locator('[data-pos-k="amount"]').fill("5")
    p.q("#addMedPosology .pos-row").first.locator('[data-pos-k="unit"]').select_option("ml")
    p.click("#addMed")
    m = _saved_med(p, "Gotas")
    assert m["notes"] == "Em jejum" and m["posology"] == [{"person": "Mia", "amount": "5", "unit": "ml"}]
    assert p.count("#addMedPosology .pos-row") == 0 and p.q("#addMedNotes").input_value() == ""


def test_form_shows_the_note_and_fills_the_posology(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(SETUP)
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    assert p.visible("#medNote") and "Agitar antes" in p.q("#medNote").text_content()
    assert p.q("#amount").input_value() == "9" and p.q("#unit").input_value() == "drops"
    assert "Posologia definida para Anna" in p.q("#recent").text_content()
    p.click('#personChips button[data-person="Tom"]')
    assert p.q("#amount").input_value() != "9" or p.q("#unit").input_value() != "drops"
    assert "Posologia definida" not in p.q("#recent").text_content()
    p.click('#medChips button[data-med="Paracetamol"]')
    assert not p.visible("#medNote")


def test_posology_can_be_changed_before_saving(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(SETUP)
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.q("#amount").fill("10")
    assert "Posologia definida" not in p.q("#recent").text_content()
    p.click("#save")
    p.page.wait_for_timeout(300)
    body = p.last()[2]
    assert body["dose_amount"] == "10" and body["dose_unit"] == "drops"


def test_details_show_both_notes(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(SETUP)
    p.el("(el._data.entries.push({ id: 'v1', person: 'Anna', medication: 'Vitamin D', taken_at: '2026-12-09 09:10', status: 'taken', dose_amount: '9', dose_unit: 'drops', notes: '' }), el._renderHistory(), true)")
    p.tab("history")
    p.el("(el._detailId = 'v1', el._renderDetail(), true)")
    text = p.q("#histDetailBody").text_content()
    assert "Notas do medicamento" in text and "Agitar antes" in text and "Notas da toma" in text


def test_quick_log_uses_the_posology(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(SETUP)
    assert p.el("el._suggestFor('Anna', 'Vitamin D').amount") == "9"
    assert p.el("el._suggestFor('Anna', 'Vitamin D').unit") == "drops"


def test_phone_posology_layout(open_panel):
    p = open_panel("classic", 390, 1400, lang="pt")
    p.el(SETUP)
    _meds(p, wide=False)
    p.click('button[data-medopen="Vitamin D"]')
    row = p.q('.posology[data-posmed="Vitamin D"] .pos-row').first
    person, amount, unit = (row.locator(f'[data-pos-k="{k}"]').bounding_box() for k in ("person", "amount", "unit"))
    assert person["width"] > 250 and amount["y"] > person["y"] and abs(amount["y"] - unit["y"]) < 2
    assert p.el("el.shadowRoot.querySelector('.pos-row [data-pos-k=\"unit\"]').scrollWidth <= el.shadowRoot.querySelector('.pos-row [data-pos-k=\"unit\"]').clientWidth + 1")
