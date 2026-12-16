import io
import re
import zipfile
from pathlib import Path

from dosary.colors import MED_COLORS

JS = (Path(__file__).parents[2] / "custom_components/dosary/www/dosary-panel.js").read_text(encoding="utf-8")


def test_page_and_server_use_the_same_palette():
    page = re.search(r"const MED_COLORS = \[([^\]]+)\]", JS).group(1).replace('"', "").replace(" ", "").split(",")
    assert page == list(MED_COLORS)


def _meds(p):
    p.tab("settings")
    p.click('#setSeg button[data-sub="meds"]')


def test_markers_appear_across_the_app(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    chip = p.q('#medChips button[data-med="Paracetamol"] .mk')
    assert chip.evaluate("(n) => getComputedStyle(n).backgroundColor") == "rgb(56, 124, 178)"
    p.tab("history")
    row = p.q("#history .h-row.has-med").filter(has_text="Paracetamol").first
    assert row.evaluate("(n) => getComputedStyle(n).borderLeftColor") == "rgb(56, 124, 178)"
    assert row.locator(".h-med .mk").count() == 1
    row.click()
    assert p.q("#histDetailTitle .mk").count() == 1
    p.tab("reminders")
    assert p.count("#reminders .rem .mk") >= 3


def test_weekly_dots_use_the_medication_color(open_panel):
    p = open_panel("d", 1280, 900, lang="pt")
    taken = p.q(".hd-row").filter(has_text="Paracetamol").first
    assert p.q('.hd-dot[data-edit]:not(.miss)').first.evaluate("(n) => getComputedStyle(n).backgroundColor") in {"rgb(56, 124, 178)", "rgb(130, 64, 199)", "rgb(34, 184, 99)", "rgb(219, 103, 106)"}
    plan = p.q(".hd-dot.plan").first
    assert plan.evaluate("(n) => getComputedStyle(n).borderTopStyle") == "dashed"
    miss = p.q(".hd-dot.miss").first
    assert miss.evaluate("(n) => getComputedStyle(n).borderTopColor") != miss.evaluate("(n) => getComputedStyle(n).getPropertyValue('--c').trim()")
    assert taken.locator(".mk").count() == 1


def test_choose_a_color_when_adding(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _meds(p)
    box = "#addMedColor"
    used = p.q(f"{box} .sw.used")
    assert used.count() == 4
    assert used.first.get_attribute("aria-disabled") == "true"
    used.first.click(force=True)
    assert "Usada por" in p.toast()
    p.q("#addMedName").fill("Gotas")
    assert p.q(f"{box} .color-preview .name").text_content() == "Gotas"
    free = p.q(f'{box} .sw:not(.used)').nth(2)
    color = free.get_attribute("data-color")
    free.click()
    assert p.q(f'{box} .sw[aria-checked="true"]').get_attribute("data-color") == color
    p.click("#addMed")
    p.page.wait_for_timeout(300)
    m = next(x for x in p.last()[2]["medications"] if x["name"] == "Gotas")
    assert m["color"] == color
    assert p.count(f'{box} .sw[aria-checked="true"]') == 0


def test_change_color_of_an_existing_medication(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _meds(p)
    p.click('button[data-medopen="Vitamin D"]')
    field = '.color-field[data-colormed="Vitamin D"]'
    assert p.q(f'{field} .sw[aria-checked="true"]').get_attribute("data-color") == "#DB676A"
    assert p.count(f"{field} .sw.used") == 3
    p.click(f'{field} .sw[data-color="#FE349D"]')
    p.page.wait_for_timeout(300)
    assert next(x for x in p.last()[2]["medications"] if x["name"] == "Vitamin D")["color"] == "#FE349D"


def test_full_palette_allows_reusing_a_long_unused_color(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el("""(() => { const used = new Set(el._settings.medications.map((m) => m.color));
      const free = MED_COLORS_FOR_TEST.filter((c) => !used.has(c));
      free.forEach((c, i) => el._settings.medications.push({ name: `Old ${i}`, color: c, min_interval_h: 0, max_per_day: 0, notes: '', posology: [] }));
      el._renderMeds(); return true; })()""".replace("MED_COLORS_FOR_TEST", str(list(MED_COLORS))))
    _meds(p)
    assert "Todas as cores estão em uso" in p.q("#addMedColor").text_content()
    old = p.q('#addMedColor .sw[data-tip="Usada por Old 0"]')
    assert old.get_attribute("aria-disabled") is None
    assert p.q('#addMedColor .sw[data-tip="Usada por Paracetamol"]').get_attribute("aria-disabled") == "true"
    old.click()
    p.q("#addMedName").fill("Nova")
    p.click("#addMed")
    p.page.wait_for_timeout(300)
    meds = {m["name"]: m["color"] for m in p.last()[2]["medications"]}
    assert meds["Nova"] == MED_COLORS[[c for c in MED_COLORS].index(meds["Nova"])] and meds["Old 0"] == ""


def _download(p, kind):
    with p.page.expect_download() as info:
        p.click("#exportBtn")
        p.click(f'#exportMenu button[data-export="{kind}"]')
    return Path(info.value.path()).read_bytes()


def test_excel_medication_cells_are_tinted(open_panel):
    p = open_panel("classic", lang="pt")
    p.tab("history")
    data = _download(p, "xlsx")
    z = zipfile.ZipFile(io.BytesIO(data))
    styles = z.read("xl/styles.xml").decode()
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    assert 'rgb="FFD3E2EE"' in styles
    assert re.search(r'<c r="D\d+" s="(8|9|10|11)" t="inlineStr"><is><t xml:space="preserve">Paracetamol', sheet)


def test_pdf_draws_the_medication_color(open_panel):
    p = open_panel("classic", lang="pt")
    p.tab("history")
    data = _download(p, "pdf")
    import pypdf
    reader = pypdf.PdfReader(io.BytesIO(data))
    content = reader.pages[0].get_contents().get_data().decode("latin-1")
    assert "0.220 0.486 0.698 rg" in content


def test_next_card_has_no_color_bar(open_panel):
    p = open_panel("a", 390, 1000, lang="pt")
    item = p.q(".nc-item").first
    assert item.locator(".mk").count() == 1
    widths = item.evaluate("(n) => [n, ...n.querySelectorAll('*')].map((x) => getComputedStyle(x).borderLeftWidth)")
    assert set(widths) <= {"0px"} or all(w == "0px" for w in widths[:3])
    assert item.evaluate("(n) => getComputedStyle(n).borderLeftWidth") == "0px"
    assert item.locator(".what").evaluate("(n) => getComputedStyle(n).borderLeftWidth") == "0px"
