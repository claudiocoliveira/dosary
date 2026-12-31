def _pick(p, person, med):
    p.click(f'#personChips button[data-person="{person}"]')
    p.click(f'#medChips button[data-med="{med}"]')


def test_no_reminder_keeps_the_switch(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _pick(p, "Anna", "Amoxicillin")
    assert p.visible("#remindToggleRow") and not p.visible("#remindChange")
    assert p.q("#remindHint").text_content() == ""


def test_fixed_time_reminder_hides_the_switch(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _pick(p, "Anna", "Paracetamol")
    assert not p.visible("#remindToggleRow") and not p.visible("#remindChange") and not p.visible("#remindFields")
    hint = p.q("#remindHint").text_content()
    assert "horas fixas" in hint and "08:00, 20:00" in hint and "Lembretes" in hint
    p.q("#amount").fill("500")
    p.click("#save")
    p.accept_warning()
    assert "reminder" not in p.last()[2]


def test_interval_reminder_can_be_changed_on_purpose(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _pick(p, "Mia", "Ibuprofen syrup")
    assert not p.visible("#remindToggleRow")
    assert "a cada 8h mantém-se" in p.q("#remindHint").text_content()
    change = p.q("#remindChange")
    assert p.visible("#remindChange") and change.text_content().strip() == "Alterar Lembrete"
    change.click()
    assert p.visible("#remindFields") and p.q("#remindEvery").input_value() == "8"
    assert "substitui" in p.q("#remindHint").text_content()
    assert change.text_content().strip() == "Manter Lembrete Atual"
    p.q("#remindEvery").fill("6")
    p.q("#remindDays").fill("2")
    p.q("#amount").fill("5")
    p.click("#save")
    p.accept_warning()
    assert p.last()[2]["reminder"] == {"interval_h": 6, "days": 2}


def test_keeping_the_current_reminder_cancels_the_change(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _pick(p, "Mia", "Ibuprofen syrup")
    p.click("#remindChange")
    p.click("#remindChange")
    assert not p.visible("#remindFields") and "mantém-se" in p.q("#remindHint").text_content()
    p.q("#amount").fill("5")
    p.click("#save")
    p.accept_warning()
    assert "reminder" not in p.last()[2]


def test_switching_medication_resets_the_change(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    _pick(p, "Mia", "Ibuprofen syrup")
    p.click("#remindChange")
    p.click('#medChips button[data-med="Amoxicillin"]')
    assert p.visible("#remindToggleRow") and not p.q("#remindOn").is_checked() and not p.visible("#remindFields")


def test_turned_off_reminders_explain_what_the_switch_does(open_panel):
    p = open_panel("classic", 1280, 1000, lang="pt")
    p.el("(el._settings.reminders.forEach((r) => { r.enabled = false; }), true)")
    _pick(p, "Mia", "Ibuprofen syrup")
    assert p.visible("#remindToggleRow") and "desligado" in p.q("#remindHint").text_content() and "substitui" in p.q("#remindHint").text_content()
    _pick(p, "Anna", "Paracetamol")
    assert p.visible("#remindToggleRow") and "cria outro" in p.q("#remindHint").text_content()
