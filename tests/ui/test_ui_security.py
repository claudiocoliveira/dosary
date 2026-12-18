import pytest
from pathlib import Path

XSS = '<img src=x onerror="window.__xss=1">'
ATTR = '"><svg onload="window.__xss=1">'
INJECT = f"""(() => {{
  const x = {XSS!r}, a = {ATTR!r};
  const s = el._data.settings;
  s.people.push(x, a);
  s.medications.push({{ name: x, min_interval_h: 0, max_per_day: 0, color: '#D7386E', notes: a, posology: [{{ person: x, amount: '1', unit: 'tablets' }}] }});
  s.medications.find((m) => m.name === 'Paracetamol').notes = x;
  s.reminders.push({{ id: 'xss1', person: x, medication: x, mode: 'times', times: ['13:00'], enabled: true, ends_at: '', until: '', skips: {{}},
    repeat: 'weekdays', every: 1, weekdays: [2], month_mode: 'day', month_day: 1, nth: 1, nth_weekday: 0, starts_on: '2026-12-01' }});
  el._data.entries.push({{ id: 'xss2', person: x, medication: x, taken_at: '2026-12-09 11:00', status: 'taken', dose_amount: '1', dose_unit: 'tablets', notes: a, logged_by: a }});
  el._data.entries.push({{ id: 'xss3', person: a, medication: 'Paracetamol', taken_at: '2026-12-09 11:30', status: 'skipped', notes: x, logged_by: x }});
  el._gapCache = null; el._render(); return true; }})()"""


def _clean(p):
    assert p.el("window.__xss === undefined")
    assert p.el("[...el.shadowRoot.querySelectorAll('img')].every((i) => !i.getAttribute('onerror'))")
    assert p.el("el.shadowRoot.querySelectorAll('svg[onload], [onerror], [onload]').length") == 0


@pytest.mark.parametrize("layout,width", [("classic", 1280), ("a", 390), ("b", 390), ("c", 390), ("d", 1280)])
def test_names_and_notes_never_run_as_code(open_panel, layout, width):
    p = open_panel(layout, width, 1000, lang="pt")
    p.el(INJECT)
    p.page.wait_for_timeout(200)
    _clean(p)
    for tab in ("history", "reminders", "settings", "log" if layout == "classic" else "home"):
        try:
            p.tab(tab)
        except Exception:
            continue
        p.page.wait_for_timeout(100)
        _clean(p)
    p.tab("history")
    p.el("(el._detailId = 'xss2', el._renderDetail(), true)")
    _clean(p)
    assert XSS in p.q("#histDetailBody").text_content() or XSS in p.q("#histDetailTitle").text_content()
    p.el("(el._showTip(el.shadowRoot.querySelector('[data-tip]')), true)")
    _clean(p)
    assert p.errors == []


def test_medication_settings_with_hostile_names(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el(INJECT)
    p.settings("meds")
    p.q("#medSettings button[data-medopen]").last.click()
    _clean(p)
    p.settings("people")
    _clean(p)
    assert p.errors == []


def test_csv_export_neutralises_formulas(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el("""(() => { el._data.entries.push({ id: 'f1', person: '=HYPERLINK("http://evil","x")', medication: '+1+1', taken_at: '2026-12-09 11:00',
      status: 'taken', notes: '@SUM(A1)', logged_by: '-2+3' }); el._data.settings.people.push('=HYPERLINK("http://evil","x")'); el._render(); return true; })()""")
    p.tab("history")
    with p.page.expect_download() as info:
        p.click("#exportBtn")
        p.click('#exportMenu button[data-export="csv"]')
    text = Path(info.value.path()).read_text(encoding="utf-8-sig")
    cells = [c.strip('"') for line in text.splitlines() for c in line.split('";"')]
    assert not any(c.startswith(("=", "+", "-", "@")) for c in cells)
    assert "'=HYPERLINK" in text and "'+1+1" in text and "'@SUM(A1)" in text and "'-2+3" in text


def test_account_without_permissions_sees_a_clear_message(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    p.el("""(el._apply({ entries: [], settings: {}, problems: [], version: el._data.version, files_version: el._data.version, targets: {}, profiles: [],
      me: { id: 'u9', perms: [], language: 'auto', detected: '' } }), true)""")
    text = p.q(".no-access").text_content()
    assert "Sem acesso ao Dosary" in text and "administrador" in text
    assert p.count("nav button") == 0 and p.count("#formPanel") == 0
    assert p.errors == []
