import pytest


def _edit(p, entry="e5", time="08:15"):
    p.q(f'button[data-edit="{entry}"]').first.click()
    p.page.wait_for_timeout(200)
    if not p.visible("#time"):
        p.click("#whenBtn")
    p.q("#time").fill(time)


@pytest.mark.parametrize("layout,w,h", [("classic", 1280, 900), ("d", 1280, 900), ("a", 1280, 900)])
def test_clicking_save_twice_after_editing_does_not_log_again(open_panel, layout, w, h):
    p = open_panel(layout, w, h)
    if layout == "d":
        p.el("el._startEdit('e5'), true")
        p.page.wait_for_timeout(200)
        if not p.visible("#time"):
            p.click("#whenBtn")
        p.q("#time").fill("08:15")
    else:
        _edit(p)
    p.click("#save")
    p.page.wait_for_timeout(150)
    p.q("#save").click(force=True)
    p.page.wait_for_timeout(300)
    assert not p.visible("#dialog")
    assert [c[:2] for c in p.writes()] == [["PUT", "dosary/entries/e5"]]


def test_double_click_save_logs_once(open_panel):
    p = open_panel("classic", 1280, 900)
    p.click('#personChips button[data-person="Mia"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.q("#save").dblclick()
    p.page.wait_for_timeout(300)
    p.q("#save").click(force=True)
    p.page.wait_for_timeout(300)
    assert [c[0] for c in p.writes()] == ["POST"]


def test_form_is_cleared_after_saving(open_panel):
    p = open_panel("classic", 1280, 900)
    p.click('#personChips button[data-person="Mia"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.click("#save")
    p.page.wait_for_timeout(300)
    assert p.count('#personChips button[aria-pressed="true"]') == 0
    assert p.count('#medChips button[aria-pressed="true"]') == 0
    assert p.q("#save").is_disabled()
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    assert not p.q("#save").is_disabled()
    p.click("#save")
    p.page.wait_for_timeout(300)
    assert [c[0] for c in p.writes()] == ["POST", "POST"]


def test_form_is_cleared_after_editing(open_panel):
    p = open_panel("classic", 1280, 900)
    _edit(p)
    p.click("#save")
    p.page.wait_for_timeout(300)
    assert p.q("#save").text_content() == "Log Dose" and p.q("#save").is_disabled()
    assert p.count('#personChips button[aria-pressed="true"]') == 0


def test_save_waits_for_every_field(open_panel):
    p = open_panel("classic", 1280, 900)
    p.el("(el._resetForm(), el._form.person = '', el._form.medication = '', el._renderLog(), true)")
    assert p.q("#save").is_disabled()
    p.click('#personChips button[data-person="Mia"]')
    assert p.q("#save").is_disabled()
    p.click('#medChips button[data-med="Vitamin D"]')
    assert not p.q("#save").is_disabled()
    p.q("#amount").fill("0")
    assert p.q("#save").is_disabled()
    p.q("#amount").fill("2")
    assert not p.q("#save").is_disabled()
    p.click("#whenBtn")
    p.q("#date").fill("")
    assert p.q("#save").is_disabled()
    p.click("#setNow")
    assert not p.q("#save").is_disabled()
    p.q("#remindOn").check(force=True)
    assert p.q("#save").is_disabled()
    p.q("#remindEvery").fill("8")
    p.q("#remindDays").fill("3")
    assert not p.q("#save").is_disabled()


def test_edit_form_has_no_own_scroll(open_panel):
    p = open_panel("d", 1280, 700)
    p.el("el._startEdit('e5'), true")
    p.page.wait_for_timeout(300)
    box = p.q("#inlineForm")
    assert box.evaluate("e => getComputedStyle(e).overflowY") == "visible"
    assert box.evaluate("e => e.scrollHeight <= e.clientHeight + 1")
    assert box.evaluate("e => e.getBoundingClientRect().height") > 700


def test_two_line_save_button_is_compact(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("el._startEdit('e5'), true")
    p.page.wait_for_timeout(200)
    assert p.q("#save").evaluate("b => parseFloat(getComputedStyle(b).lineHeight) / parseFloat(getComputedStyle(b).fontSize)") <= 1.2


@pytest.mark.parametrize("layout,w,h", [("classic", 1280, 900), ("d", 1280, 900), ("a", 390, 844)])
def test_form_opens_empty(open_panel, layout, w, h):
    p = open_panel(layout, w, h)
    p.js("localStorage.setItem('dosary.lastPerson', 'Mia'); localStorage.setItem('dosary.lastMedication', 'Vitamin D')")
    p.page.reload()
    p.page.wait_for_function("() => { const el = document.querySelector('dosary-panel'); return el && el._built; }")
    if layout == "a":
        p.click(".ha-cta .cta")
    assert p.count('#personChips button[aria-pressed="true"]') == 0
    assert p.count('#medChips button[aria-pressed="true"]') == 0
    assert p.q("#amount").input_value() == ""
    assert p.q("#save").is_disabled()


def test_log_now_on_the_card_fills_the_form(open_panel):
    p = open_panel("d", 1280, 900)
    p.click("#homeNext .go")
    p.page.wait_for_timeout(200)
    assert p.q('#personChips button[data-person="Mia"]').get_attribute("aria-pressed") == "true"
    assert p.q('#medChips button[data-med="Ibuprofen syrup"]').get_attribute("aria-pressed") == "true"
    assert p.q("#amount").input_value() == "5"
    assert not p.q("#save").is_disabled()
