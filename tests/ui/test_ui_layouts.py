import pytest

SIZES = [(390, 844), (1440, 900)]


@pytest.mark.parametrize("width,height", SIZES)
def test_timeline(open_panel, width, height):
    p = open_panel("a", width, height)
    p.click(".next-card .go")
    p.page.wait_for_timeout(200)
    assert p.writes() == []
    assert p.q('#personChips button[data-person="Mia"]').get_attribute("aria-pressed") == "true"
    assert p.q('#medChips button[data-med="Ibuprofen syrup"]').get_attribute("aria-pressed") == "true"
    p.click("#save")
    p.accept_warning()
    assert p.last()[:2] == ["POST", "dosary/entries"]
    if p.sheet_open():
        p.click("#sheetClose")
    p.click(".next-card .skip")
    p.page.wait_for_timeout(300)
    assert "skip" in p.last()[1]
    if width < 900:
        p.click(".ha-cta .cta")
        assert p.sheet_open()
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.click("#save")
    p.accept_warning()
    assert p.last()[0] == "POST" and p.last()[2]["person"] == "Anna" and p.last()[2]["medication"] == "Vitamin D"
    assert not p.sheet_open()
    p.click(".ha-line button[data-edit]")
    p.click("#save")
    p.accept_warning()
    assert p.last()[0] == "PUT"
    assert p.errors == []


@pytest.mark.parametrize("width,height", SIZES)
def test_by_person(open_panel, width, height):
    p = open_panel("b", width, height)
    p.click('.hb-card[data-bperson="Mia"]')
    assert p.count(".hb-head") == 1
    p.click(".hb-med .btn")
    p.accept_warning()
    assert p.last()[0] == "POST" and p.last()[2]["person"] == "Mia"
    p.click(".hb-med button[data-open]")
    assert p.sheet_open()
    assert p.q('#personChips button[aria-pressed="true"]').text_content().strip().endswith("Mia")
    p.click("#sheetClose")
    p.click("button[data-bback]")
    assert p.count(".hb-grid") == 1
    assert p.errors == []


@pytest.mark.parametrize("width,height", SIZES)
def test_step_by_step(open_panel, width, height):
    p = open_panel("c", width, height)
    p.click('button[data-cperson="Tom"]')
    p.click('button[data-cmed="Vitamin D"]')
    p.q("#cNote").fill("after dinner")
    p.click("button[data-cconfirm]")
    p.accept_warning()
    assert p.last()[2]["notes"] == "after dinner" and p.last()[2]["medication"] == "Vitamin D"
    assert p.count(".hc-done") == 1
    p.click("button[data-cundo]")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "DELETE"
    assert p.count("button[data-cperson]") > 0
    assert p.errors == []


@pytest.mark.parametrize("width,height", SIZES)
def test_weekly(open_panel, width, height):
    p = open_panel("d", width, height)
    p.click(".hd-dot[data-edit]")
    assert p.sheet_open() or width >= 1000
    if p.sheet_open():
        p.click("#sheetClose")
    else:
        p.click("#cancelEdit")
    p.click('button[data-dweek="-1"]')
    assert "Week" in p.q(".hd-head .h-title").text_content()
    assert p.el("[...el.shadowRoot.querySelector('.hd-head > div').children].map(x => x.tagName)") == ["H1", "P"]
    p.click('button[data-dweek="0"]')
    assert p.errors == []


def test_weekly_dots_read_left_to_right_three_per_row(open_panel):
    p = open_panel("d", 1280, 800)
    p.js("""async () => {
      const pad = (n) => String(n).padStart(2, "0");
      const d = new Date(Date.now() - 86400000);
      const day = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
      for (const [t, s] of [["06:00", "taken"], ["08:00", "taken"], ["10:00", "skipped"], ["12:00", "taken"], ["14:00", "taken"]])
        await window.hass.callApi("POST", "dosary/entries", { person: "Mia", medication: "Amoxicillin", taken_at: `${day} ${t}`, status: s });
      await document.querySelector("dosary-panel")._load(true);
    }""")
    p.page.wait_for_timeout(300)
    find = """() => [...document.querySelector('dosary-panel').shadowRoot.querySelectorAll('.hd-cell')]
      .filter((c) => c.querySelectorAll('.hd-dot').length >= 5)
      .map((c) => [...c.querySelectorAll('.hd-dot')].map((d) => { const b = d.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.left)]; }))"""
    cells = p.js(find)
    assert cells
    dots = cells[0]
    rows = sorted({top for top, _ in dots})
    assert len(rows) == 2 and sum(1 for top, _ in dots if top == rows[0]) == 3
    assert dots == sorted(dots)
    assert p.q(".hd-cell").first.evaluate("(c) => getComputedStyle(c).borderLeftStyle") == "solid"


def test_switch_layout_in_settings(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("general")
    p.click('#layoutSeg button[data-layout="b"]')
    assert p.el("el.classList.contains('lay-b')") and p.js("localStorage.getItem('dosary.layout')") == "b"
    assert p.visible("#sub-general")
    p.click('#layoutSeg button[data-layout="classic"]')
    assert p.visible('nav button[data-tab="log"]')
    assert p.errors == []


def test_automatic_layout_follows_the_width(open_panel):
    assert open_panel("auto", 390, 844).el("el.classList.contains('lay-a')")
    assert open_panel("auto", 1280, 800).el("el.classList.contains('lay-d')")


def test_timeline_lists_today_newest_first(open_panel):
    p = open_panel("a", 390, 844)
    times = p.q(".ha-line .t").all_text_contents()
    assert len(times) > 2 and times == sorted(times, reverse=True)


def test_floating_bottom_bar(open_panel):
    p = open_panel("a", 390, 844)
    nav = p.q("nav").bounding_box()
    assert nav["x"] >= 6 and 844 - (nav["y"] + nav["height"]) >= 6
    active = p.q('nav button[aria-selected="true"]').evaluate("(b) => getComputedStyle(b).backgroundColor")
    assert active not in ("rgba(0, 0, 0, 0)", "transparent")


def test_log_form_survives_switching_layouts(open_panel):
    p = open_panel("auto", 1280, 900)
    p.settings("general")
    for lay in ("a", "b", "classic", "c", "d", "auto", "a", "auto"):
        p.click(f'#layoutSeg button[data-layout="{lay}"]')
        p.page.wait_for_timeout(150)
    p.tab("home")
    assert p.el("!!el.shadowRoot.getElementById('formPanel')")
    assert p.visible("#inlineForm #formPanel") and p.visible("#personChips")
    p.click('#personChips button[data-person="Mia"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.click("#save")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "POST"
    assert p.errors == []


def test_log_form_survives_switching_on_a_phone(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("general")
    for lay in ("d", "classic", "a"):
        p.click(f'#layoutSeg button[data-layout="{lay}"]')
        p.page.wait_for_timeout(150)
    assert p.el("!!el.shadowRoot.getElementById('formPanel')")
