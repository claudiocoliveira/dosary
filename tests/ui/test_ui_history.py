import io

import pypdf


def _pdf(p):
    with p.page.expect_download() as info:
        p.click("#exportBtn")
        p.click('#exportMenu button[data-export="pdf"]')
    data = open(info.value.path(), "rb").read()
    reader = pypdf.PdfReader(io.BytesIO(data))
    return info.value.suggested_filename, data, reader, "\n".join(page.extract_text() for page in reader.pages)


def test_phone_row_keeps_each_detail_on_its_own_line(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    row = p.q('#history .h-row').nth(2)
    assert "Ibuprofen syrup" in row.locator(".h-med").text_content()
    assert row.locator(".h-who > span").last.text_content().strip() == "Mia"
    assert row.locator(".h-note").text_content() == "Fever"
    assert "Anna" not in row.text_content()
    boxes = [row.locator(sel).bounding_box() for sel in (".h-med", ".h-who", ".h-note")]
    assert boxes[0]["y"] < boxes[1]["y"] < boxes[2]["y"]


def test_phone_details_open_and_close(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    assert not p.visible("#histDetail")
    p.open_entry(2)
    assert p.visible("#histDetail") and p.visible("#histScrim")
    text = p.q("#histDetailBody").text_content()
    for part in ("Mia", "Fever", "Anna", "5 ml", "Taken"):
        assert part in text
    p.page.keyboard.press("Escape")
    assert not p.visible("#histDetail") and not p.visible("#histScrim")
    p.open_entry(2)
    p.q("#histScrim").click(position={"x": 20, "y": 20})
    assert not p.visible("#histDetail")


def test_phone_edit_from_details(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    p.open_entry(0)
    p.click("#histDetail button[data-edit]")
    p.page.wait_for_timeout(200)
    assert not p.visible("#histDetail") and p.sheet_open()
    assert p.q("#sheetTitle").text_content() == "Editing entry"
    assert not p.visible(".editing-bar")
    save, cancel = p.q("#save").bounding_box(), p.q("#cancelEdit").bounding_box()
    assert cancel["y"] > save["y"] + save["height"] - 1


def test_phone_delete_from_details(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    total = p.rows()
    p.open_entry(0)
    p.click("#histDetail button[data-del]")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "DELETE" and p.rows() == total - 1
    assert not p.visible("#histDetail")


def test_phone_filters_behind_a_button(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    assert not p.visible("#fMed") and p.visible("#filters") and not p.visible("#filterBadge")
    p.click("#openFilters")
    assert p.visible("#fMed")
    p.q("#fStatus").select_option("skipped")
    p.page.wait_for_timeout(150)
    assert p.q("#fDone").text_content() == "See Results (1)"
    p.click("#fDone")
    assert not p.visible("#fMed") and p.rows() == 1
    assert p.q("#filterBadge").text_content() == "1"
    p.click("#fClear")
    assert not p.visible("#filterBadge") and p.rows() > 1


def test_desktop_columns(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("history")
    assert p.visible("#fMed") and p.visible("#filtersSide") and not p.visible("#openFilters") and not p.visible("#filters")
    assert p.visible(".h-headrow") and p.visible("#histDetail")
    assert "Choose an entry" in p.q("#histDetailBody").text_content()
    assert not p.visible("#histDetail .pane-close")
    p.open_entry(1)
    assert p.q("#history .h-row").nth(1).get_attribute("aria-current") == "true"
    assert p.q("#histDetailTitle").text_content() == "Paracetamol"
    p.click('#filtersSide button[data-filter="Mia"]')
    assert p.rows() == 2
    assert "Choose an entry" in p.q("#histDetailBody").text_content()


def test_desktop_cancel_next_to_save(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("history")
    p.open_entry(0)
    p.click("#histDetail button[data-edit]")
    p.page.wait_for_timeout(200)
    save, cancel = p.q("#save").bounding_box(), p.q("#cancelEdit").bounding_box()
    assert abs(save["y"] - cancel["y"]) < 2 and cancel["x"] < save["x"]
    assert abs(save["width"] - cancel["width"]) < 2 and abs(save["height"] - cancel["height"]) < 2
    p.click("#cancelEdit")
    assert not p.visible("#cancelEdit")


def test_details_without_permission_have_no_buttons(open_panel):
    p = open_panel("classic", 1280, 900, perms="log")
    p.tab("history")
    p.open_entry(2)
    assert p.count("#histDetail button[data-edit]") == 0 and p.count("#histDetail button[data-del]") == 0


def test_export_menu(open_panel):
    p = open_panel("classic")
    p.tab("history")
    assert not p.visible("#exportMenu")
    p.click("#exportBtn")
    assert p.visible("#exportMenu") and p.count("#exportMenu button[data-export]") == 3
    assert p.q("#exportBtn").get_attribute("aria-expanded") == "true"
    p.page.keyboard.press("Escape")
    assert not p.visible("#exportMenu")
    p.click("#exportBtn")
    p.click("#histCount")
    assert not p.visible("#exportMenu")


def test_pdf_has_the_filtered_entries(open_panel):
    p = open_panel("classic")
    p.tab("history")
    p.q("#fMed").select_option("Ibuprofen syrup")
    p.page.wait_for_timeout(150)
    name, data, reader, text = _pdf(p)
    assert name.endswith(".pdf") and data.startswith(b"%PDF-1.4")
    assert "Medication History" in text and "Medication: Ibuprofen syrup" in text
    assert text.count("Ibuprofen syrup") == 1 + p.rows()
    assert "Paracetamol" not in text and "Fever" in text and "Page 1 of 1" in text


def test_pdf_in_portuguese_keeps_accents(open_panel):
    p = open_panel("classic", lang="pt")
    p.tab("history")
    _, _, _, text = _pdf(p)
    assert "Histórico de Medicamentos" in text and "Não tomada" in text and "Página 1 de 1" in text


def test_long_pdf_has_several_pages(open_panel):
    p = open_panel("classic")
    p.el("""(() => {
        for (let i = 0; i < 150; i++) el._data.entries.push({ id: 'p' + i, taken_at: '2026-11-01 08:' + String(i % 60).padStart(2, '0'),
          person: 'Tom', medication: 'Vitamin D', dose_amount: '1', dose_unit: 'capsules', status: 'taken',
          notes: i % 7 ? '' : 'a long note that should wrap onto more than one line inside its column (x)', logged_by: 'Tom' });
        el._renderHistory(); return true; })()""")
    p.tab("history")
    _, _, reader, text = _pdf(p)
    assert len(reader.pages) > 2
    assert f"Page {len(reader.pages)} of {len(reader.pages)}" in text
    assert text.count("Vitamin D") >= 151


def test_save_and_cancel_same_size_in_every_language(open_panel):
    for lang in ("pt", "de", "fr", "es", "it"):
        p = open_panel("classic", 1280, 900, lang=lang)
        p.tab("history")
        p.open_entry(0)
        p.click("#histDetail button[data-edit]")
        p.page.wait_for_timeout(150)
        save, cancel = p.q("#save").bounding_box(), p.q("#cancelEdit").bounding_box()
        assert abs(save["width"] - cancel["width"]) < 2 and abs(save["height"] - cancel["height"]) < 2, lang
