def test_reminder_form_is_cleared_when_leaving_the_tab(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.q("#rPerson").select_option("Mia")
    p.q("#rTimes").fill("8, 20")
    p.q("#rUntil").fill("2026-12-20")
    p.tab("history")
    p.tab("reminders")
    assert p.q("#rTimes").input_value() == "" and p.q("#rUntil").input_value() == ""
    assert p.q("#rPerson").input_value() == ""


def test_reminder_edit_ends_when_leaving_the_tab(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r3"]')
    assert p.q("#rTimes").input_value() != ""
    p.tab("log")
    p.tab("reminders")
    assert p.q("#remTitle").text_content() == "New Reminder"
    assert p.q("#rTimes").input_value() == "" and not p.visible("#cancelRem")
    assert p.count(".rem.editing") == 0


def _fast(p):
    p.el("(el._formIdleMs = 400, true)")


def test_log_form_clears_after_being_left_alone(open_panel):
    p = open_panel("classic")
    _fast(p)
    p.click('#personChips button[data-person="Mia"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.q("#notes").fill("after lunch")
    p.page.wait_for_timeout(700)
    assert p.count('#personChips button[aria-pressed="true"]') == 0
    assert p.q("#notes").input_value() == "" and p.q("#save").is_disabled()


def test_any_change_restarts_the_wait(open_panel):
    p = open_panel("classic")
    p.el("(el._formIdleMs = 1500, true)")
    p.click('#personChips button[data-person="Mia"]')
    p.page.wait_for_timeout(1000)
    p.click('#medChips button[data-med="Vitamin D"]')
    p.page.wait_for_timeout(1000)
    assert p.q('#personChips button[data-person="Mia"]').get_attribute("aria-pressed") == "true"
    p.el("(el._render(), el._render(), true)")
    p.page.wait_for_timeout(1000)
    assert p.count('#personChips button[aria-pressed="true"]') == 0


def test_log_now_sheet_clears_and_closes(open_panel):
    p = open_panel("a", 390, 844)
    _fast(p)
    p.click(".next-card .go")
    assert p.sheet_open()
    p.page.wait_for_timeout(700)
    assert not p.sheet_open()
    p.click(".ha-cta .cta")
    assert p.count('#personChips button[aria-pressed="true"]') == 0


def test_editing_is_cancelled_after_being_left_alone(open_panel):
    p = open_panel("classic")
    _fast(p)
    p.el("(el._startEdit('e5'), true)")
    p.q("#notes").fill("checked")
    p.page.wait_for_timeout(700)
    assert not p.el("el._form.editing")
    assert p.q("#notes").input_value() == "" and p.q("#save").text_content() == "Log Dose"
    assert p.count('#personChips button[aria-pressed="true"]') == 0
    assert p.writes() == []


def test_editing_without_changes_is_also_cancelled(open_panel):
    p = open_panel("a", 390, 844)
    _fast(p)
    p.el("(el._startEdit('e5'), true)")
    assert p.sheet_open()
    p.page.wait_for_timeout(700)
    assert not p.sheet_open() and not p.el("el._form.editing")


def test_cancel_leaves_the_form_empty(open_panel):
    p = open_panel("classic")
    p.el("(el._startEdit('e5'), true)")
    p.click("#cancelEdit")
    assert p.count('#personChips button[aria-pressed="true"]') == 0 and p.q("#save").is_disabled()


def test_save_label_when_editing(open_panel):
    p = open_panel("classic", lang="pt")
    p.el("(el._startEdit('e5'), true)")
    assert p.q("#save").text_content() == "Guardar"


def test_settings_always_open_on_general(open_panel):
    p = open_panel("classic", 1280, 900)
    p.settings("meds")
    p.tab("history")
    p.tab("settings")
    assert p.visible("#sub-general") and not p.visible("#sub-meds")


def test_settings_on_phone_open_on_the_menu_and_general(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("people")
    p.tab("home")
    p.tab("settings")
    assert p.visible("#setMenu")
    assert p.el("el._sub") == "general"
