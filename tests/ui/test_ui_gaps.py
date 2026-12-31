import pytest
import io
import zipfile

import openpyxl
import pypdf


def _download(p, kind):
    with p.page.expect_download() as info:
        p.click("#exportBtn")
        p.click(f'#exportMenu button[data-export="{kind}"]')
    return info.value.suggested_filename, open(info.value.path(), "rb").read()


def _row(p, med, person):
    return p.q("#history .h-row").filter(has_text=med).filter(has_text=person).first


def test_phone_rows_show_the_time_since_the_previous_dose(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    gap = _row(p, "Paracetamol", "Anna").locator(".h-gap")
    assert "11h50" in gap.text_content() and "since the previous one (yesterday, 21:10)" in gap.text_content()
    assert "First dose" in _row(p, "Amoxicillin", "Tom").locator(".h-gap").text_content()
    skipped = p.q("#history .h-row.skipped").first
    assert skipped.locator(".h-gap").get_attribute("class") == "h-gap empty"


def test_skipped_doses_do_not_count_as_previous(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("history")
    mia = p.q("#history .h-row").filter(has_text="Fever").first
    assert "First dose" in mia.locator(".h-gap").text_content()


def test_gap_below_the_minimum_is_highlighted(open_panel):
    p = open_panel("a", 390, 844)
    p.el("(el._data.settings.medications.find((m) => m.name === 'Paracetamol').min_interval_h = 24, el._renderHistory(), true)")
    p.tab("history")
    gap = _row(p, "Paracetamol", "Anna").locator(".h-gap")
    assert "short" in gap.get_attribute("class") and gap.locator(".gap-pill").text_content() == "Minimum 24h"


def test_desktop_interval_column(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("history")
    assert "Interval" in p.q(".h-headrow").text_content()
    gap = _row(p, "Paracetamol", "Anna").locator(".h-gap")
    assert gap.locator(".g-short").is_visible() and not gap.locator(".g-long").is_visible()
    assert gap.locator(".g-short").text_content() == "11h50"


def test_details_show_previous_and_next(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("history")
    _row(p, "Paracetamol", "Anna").click()
    text = p.q("#histDetailBody").text_content()
    assert "Since the previous one" in text and "11h50 (yesterday, 21:10)" in text
    assert "Next planned dose" in text and "20:00" in text
    p.q("#history .h-row").filter(has=p.page.locator(".h-t", has_text="21:10")).first.click()
    text = p.q("#histDetailBody").text_content()
    assert "Next dose" in text and "11h50 later" in text


def test_details_next_planned_without_reminder(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("history")
    p.el("(el._data.settings.medications.find((m) => m.name === 'Amoxicillin').min_interval_h = 0, el._renderHistory(), true)")
    _row(p, "Amoxicillin", "Tom").click()
    assert "No reminder" in p.q("#histDetailBody").text_content()
    p.el("(el._data.settings.medications.find((m) => m.name === 'Amoxicillin').min_interval_h = 8, el._renderHistory(), true)")
    assert "from 18:00" in p.q("#histDetailBody").text_content()


def test_excel_export_is_a_real_workbook(open_panel):
    p = open_panel("classic", lang="pt")
    p.tab("history")
    name, data = _download(p, "xlsx")
    assert name.endswith(".xlsx")
    wb = openpyxl.load_workbook(io.BytesIO(data))
    ws = wb.active
    assert ws.title == "Histórico" and ws["B1"].value == "Histórico de Medicamentos"
    assert ws["B2"].value.startswith("Exportado da app Dosary em") and ws["B3"].value == "Todos os registos"
    assert [c.value for c in ws[5]] == ["Dia", "Hora", "Pessoa", "Medicamento", "Dose", "Unidade", "Estado", "Intervalo", "Notas", "Registado por"]
    assert ws.freeze_panes == "A6" and ws.auto_filter.ref.startswith("A5:J")
    files = zipfile.ZipFile(io.BytesIO(data)).namelist()
    assert [n for n in files if n.startswith("xl/media/")] == ["xl/media/logo.png"]
    assert "xl/drawings/drawing1.xml" in files and "xl/worksheets/_rels/sheet1.xml.rels" in files
    rows = [[c.value for c in r] for r in ws.iter_rows(min_row=6)]
    assert len(rows) == p.rows()
    anna = next(r for r in rows if r[2] == "Anna" and r[3] == "Paracetamol" and r[7] != "Primeira")
    assert anna[0].year == 2026 and anna[1].hour == 9 and anna[4] == 500 and anna[7] == "11h50"


def test_excel_export_follows_the_filters(open_panel):
    p = open_panel("classic")
    p.tab("history")
    p.click('#filtersSide button[data-filter="Mia"]')
    _, data = _download(p, "xlsx")
    ws = openpyxl.load_workbook(io.BytesIO(data)).active
    assert ws["B3"].value == "Person: Mia"
    assert {r[2] for r in ws.iter_rows(min_row=6, values_only=True)} == {"Mia"}


def test_pdf_has_logo_and_interval(open_panel):
    p = open_panel("classic")
    p.tab("history")
    _, data = _download(p, "pdf")
    assert b"/Subtype /Image" in data and b"/DCTDecode" in data
    text = "\n".join(pg.extract_text() for pg in pypdf.PdfReader(io.BytesIO(data)).pages)
    assert "Exported from the Dosary app on" in text and "Interval" in text and "11h50" in text


def test_csv_has_the_interval_column(open_panel):
    p = open_panel("classic")
    p.tab("history")
    _, data = _download(p, "csv")
    lines = data.decode("utf-8-sig").split("\r\n")
    assert '"Interval"' in lines[0]
    assert any('"11h50"' in line for line in lines[1:])


def test_long_gaps_are_shown_in_days_weeks_months_and_years(open_panel):
    p = open_panel("a", 390, 844)
    cases = [(23.5, "23h30"), (24, "1 day"), (47.9, "1 day"), (48, "2 days"), (24 * 7, "1 week"),
             (24 * 20, "2 weeks"), (24 * 30, "1 month"), (24 * 90, "3 months"), (24 * 365, "1 year"), (24 * 800, "2 years")]
    for hours, text in cases:
        assert p.el(f"el._fmtGap({hours})") == text


def test_long_gap_in_the_row_and_in_portuguese(open_panel):
    p = open_panel("a", 390, 844, lang="pt")
    assert [p.el(f"el._fmtGap({h})") for h in (24, 72, 24 * 14, 24 * 60)] == ["1 dia", "3 dias", "2 semanas", "2 meses"]
    p.el("""(() => { const e = el._data.entries.find((x) => x.person === 'Anna' && x.medication === 'Paracetamol' && x.status !== 'skipped');
      const prev = el._data.entries.filter((x) => x.person === 'Anna' && x.medication === 'Paracetamol' && x.status !== 'skipped' && x.id !== e.id)
        .sort((a, b) => a.taken_at < b.taken_at ? 1 : -1)[0];
      const d = new Date(e.taken_at.replace(' ', 'T')); d.setDate(d.getDate() - 3);
      const s = (n) => String(n).padStart(2, '0');
      prev.taken_at = `${d.getFullYear()}-${s(d.getMonth() + 1)}-${s(d.getDate())} ${s(d.getHours())}:${s(d.getMinutes())}`;
      el._gapCache = null; el._renderHistory(); return true; })()""")
    p.tab("history")
    gap = _row(p, "Paracetamol", "Anna").locator(".h-gap b").first
    assert gap.text_content() == "3 dias"


def test_minimum_pill_stays_on_one_centred_line(open_panel):
    for w, h in ((390, 844), (1280, 800)):
        p = open_panel("a", w, h)
        p.el("(el._data.settings.medications.find((m) => m.name === 'Paracetamol').min_interval_h = 24, el._renderHistory(), true)")
        p.tab("history")
        pill = _row(p, "Paracetamol", "Anna").locator(".gap-pill")
        style = pill.evaluate("(n) => { const c = getComputedStyle(n); return [c.whiteSpace, c.justifyContent, c.textAlign, n.getBoundingClientRect().height, parseFloat(c.lineHeight) || 0]; }")
        assert style[0] == "nowrap" and style[1] == "center" and style[2] == "center"
        assert style[3] < 24


def test_details_show_the_exact_interval(open_panel):
    p = open_panel("a", 390, 844)
    nb = " "
    cases = [(11 + 50 / 60, "11h50"), (24, f"1{nb}day"), (24 * 23 + 12.5, f"3{nb}weeks 2{nb}days 12h30"),
             (24 * 7 + 0.5, f"1{nb}week 30 min"), (24 * 366 + 2, f"1{nb}year 1{nb}day 2h")]
    for hours, text in cases:
        assert p.el(f"el._fmtGapExact({hours})") == text
    pt = open_panel("a", 390, 844, lang="pt")
    assert pt.el(f"el._fmtGapExact({24 * 23 + 12.5})") == f"3{nb}semanas 2{nb}dias 12h30"


def test_details_use_the_exact_interval_while_the_list_rounds(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("""(() => { const e = el._data.entries.find((x) => x.person === 'Anna' && x.medication === 'Paracetamol' && x.status !== 'skipped');
      const prev = el._data.entries.filter((x) => x.person === 'Anna' && x.medication === 'Paracetamol' && x.status !== 'skipped' && x.id !== e.id)
        .sort((a, b) => a.taken_at < b.taken_at ? 1 : -1)[0];
      const d = new Date(e.taken_at.replace(' ', 'T')); d.setMinutes(d.getMinutes() - (23 * 24 + 12.5) * 60);
      const s = (n) => String(n).padStart(2, '0');
      prev.taken_at = `${d.getFullYear()}-${s(d.getMonth() + 1)}-${s(d.getDate())} ${s(d.getHours())}:${s(d.getMinutes())}`;
      el._gapCache = null; el._renderHistory(); return true; })()""")
    p.tab("history")
    row = _row(p, "Paracetamol", "Anna")
    assert row.locator(".h-gap b").first.text_content() == "3 semanas"
    row.click()
    assert "3 semanas 2 dias 12h30" in p.q("#histDetailBody").text_content()


def test_desktop_history_has_room_under_the_header(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.tab("history")
    head = p.q("#tab-history .h-headrow").bounding_box()
    day = p.q("#history .day-head").first.bounding_box()
    assert day["y"] - (head["y"] + head["height"]) >= 12


@pytest.mark.parametrize("width", [1280, 1600])
def test_desktop_history_columns_are_wide_enough(open_panel, width):
    p = open_panel("classic", width, 900, lang="pt")
    p.tab("history")
    cols = p.el("[...el.shadowRoot.querySelectorAll('#tab-history .h-headrow > *')].map((n) => Math.round(n.getBoundingClientRect().width))")
    assert cols[3] >= 112 and cols[4] >= 150
    if width > 1480:
        assert p.q("#tab-history .hist-main").bounding_box()["width"] >= 850
    p.tab("log")
    assert p.el("getComputedStyle(el.shadowRoot.querySelector('main')).maxWidth") == "1180px"
