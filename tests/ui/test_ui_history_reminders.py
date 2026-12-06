def test_history_filters(open_panel):
    p = open_panel("classic")
    p.tab("history")
    total = p.count("#history .dose")
    p.q("#fMed").select_option("Paracetamol")
    p.page.wait_for_timeout(150)
    assert 0 < p.count("#history .dose") < total
    p.q("#fMed").select_option("")
    p.q("#fStatus").select_option("skipped")
    p.page.wait_for_timeout(150)
    assert p.count("#history .dose") == 1
    p.click("#fClear")
    p.q("#fNotes").fill("fever")
    p.page.wait_for_timeout(200)
    assert p.count("#history .dose") == 1
    p.click("#fClear")
    p.click('button.chip[data-filter="Mia"]')
    assert p.count("#history .dose") == 2


def test_editing_a_skipped_dose(open_panel):
    p = open_panel("classic")
    p.el("el._startEdit(el._data.entries.find((e) => e.status === 'skipped').id)")
    p.page.wait_for_timeout(200)
    assert p.visible(".editing-bar") and p.visible("#markTaken") and p.visible("#cancelEdit")
    p.click("#markTaken")
    p.click("#save")
    p.accept_warning()
    assert p.last()[0] == "PUT" and p.last()[2]["status"] == "taken"


def test_log_with_reminder(open_panel):
    p = open_panel("classic")
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Amoxicillin"]')
    p.q("#remindOn").check(force=True)
    p.page.wait_for_timeout(150)
    p.q("#remindEvery").fill("8")
    p.q("#remindDays").fill("5")
    p.click("#save")
    p.accept_warning()
    assert p.last()[2]["reminder"] == {"interval_h": 8, "days": 5}


def test_add_and_remove_reminder(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.q("#rPerson").select_option("Anna")
    p.q("#rMed").select_option("Vitamin D")
    p.q("#rTimes").fill("9:00, 21:30")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    added = [r for r in p.last()[2]["reminders"] if r["person"] == "Anna" and r["medication"] == "Vitamin D"]
    assert added and added[0]["times"] == ["09:00", "21:30"]
    p.click("input[data-toggle]")
    p.page.wait_for_timeout(300)
    assert p.last()[1] == "dosary/settings"
    count = p.count("[data-rmrem]")
    p.click("[data-rmrem]")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.count("[data-rmrem]") == count - 1


def test_skip_and_restore_next_alert(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click("button[data-skip]")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "POST" and "/skip" in p.last()[1]
    assert "Tom" in p.toast()
    p.click("button[data-unskip]")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "DELETE"


def test_reminder_columns_are_aligned(open_panel):
    p = open_panel("classic", 1280, 800)
    p.tab("reminders")
    tops = p.js("() => [...document.querySelector('dosary-panel').shadowRoot.querySelectorAll('#tab-reminders .split > *')].map((x) => Math.round(x.getBoundingClientRect().top))")
    assert len(set(tops)) == 1
