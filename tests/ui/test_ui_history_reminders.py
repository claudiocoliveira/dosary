import pytest


def test_history_filters(open_panel):
    p = open_panel("classic")
    p.tab("history")
    total = p.rows()
    p.q("#fMed").select_option("Paracetamol")
    p.page.wait_for_timeout(150)
    assert 0 < p.rows() < total
    p.q("#fMed").select_option("")
    p.q("#fStatus").select_option("skipped")
    p.page.wait_for_timeout(150)
    assert p.rows() == 1
    p.click("#fClear")
    p.q("#fNotes").fill("fever")
    p.page.wait_for_timeout(200)
    assert p.rows() == 1
    p.click("#fClear")
    p.click('button.chip[data-filter="Mia"]')
    assert p.rows() == 2


def test_editing_a_skipped_dose(open_panel):
    p = open_panel("classic")
    p.el("el._startEdit(el._data.entries.find((e) => e.status === 'skipped').id)")
    p.page.wait_for_timeout(200)
    assert p.visible(".editing-bar") and p.visible("#cancelEdit")
    assert p.count("#markTaken") == 0
    assert "not taken" in p.q("#editingText").text_content()
    assert p.q("#save").text_content() == "Save as Taken"
    assert p.q("#amount").input_value() == "5"
    assert p.q("#cancelEdit").evaluate("b => b.closest('.save-row') !== null")
    p.click("#save")
    p.accept_warning()
    assert p.last()[0] == "PUT" and p.last()[2]["status"] == "taken" and p.last()[2]["dose_amount"] == "5"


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


def test_edit_reminder(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r3"]')
    assert p.q("#remTitle").text_content() == "Edit Reminder"
    assert p.q("#rPerson").input_value() == "Anna" and p.q("#rMed").input_value() == "Paracetamol"
    assert p.q("#rTimes").input_value() == "08:00, 20:00" and p.visible("#cancelRem")
    assert p.count(".rem.editing") == 1
    p.q("#rTimes").fill("9:00, 21:00")
    p.q("#rMed").select_option("Vitamin D")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    saved = [r for r in p.last()[2]["reminders"] if r["id"] == "r3"]
    assert saved and saved[0]["times"] == ["09:00", "21:00"] and saved[0]["medication"] == "Vitamin D"
    assert len(p.last()[2]["reminders"]) == 3
    assert "updated" in p.toast()
    assert p.q("#remTitle").text_content() == "New Reminder" and not p.visible("#cancelRem")


def test_edit_reminder_keeps_its_state(open_panel):
    p = open_panel("classic")
    p.js("""async () => {
      const el = document.querySelector('dosary-panel');
      const s = JSON.parse(JSON.stringify(el._settings));
      const r = s.reminders.find((x) => x.id === 'r1');
      Object.assign(r, { enabled: false, ends_at: '2026-12-12 10:00', from_entry: 'e4', skips: { u2: '2026-12-09 18:00' } });
      el._apply(await el._api('PUT', 'settings', s));
    }""")
    p.tab("reminders")
    p.click('button[data-editrem="r1"]')
    assert p.q("#rMode").input_value() == "interval" and p.q("#rInterval").input_value() == "8"
    assert p.q("#rUntil").input_value() == "2026-12-12"
    p.q("#rInterval").fill("6")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r1 = next(r for r in p.last()[2]["reminders"] if r["id"] == "r1")
    assert (r1["interval_h"], r1["enabled"], r1["ends_at"], r1["from_entry"], r1["skips"]) == (6, False, "2026-12-12 10:00", "e4", {"u2": "2026-12-09 18:00"})
    p.click('button[data-editrem="r1"]')
    p.q("#rUntil").fill("2026-12-20")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r1 = next(r for r in p.last()[2]["reminders"] if r["id"] == "r1")
    assert (r1["until"], r1["ends_at"]) == ("", "2026-12-20 10:00")


def test_change_the_next_alert_time(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r2"]')
    assert p.visible("#rNext") and p.q("#rNext").input_value() == "2026-12-09T21:00"
    p.q("#rNext").fill("2026-12-09T22:30")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r2 = next(r for r in p.last()[2]["reminders"] if r["id"] == "r2")
    assert (r2["next_at"], r2["next_from"], r2["times"]) == ("2026-12-09 22:30", "2026-12-09 12:00", ["21:00"])
    status = p.q(".rem", ).filter(has_text="Vitamin D").text_content()
    assert "22:30" in status and "changed" in status
    p.click('button[data-resetnext="r2"]')
    p.page.wait_for_timeout(300)
    r2 = next(r for r in p.last()[2]["reminders"] if r["id"] == "r2")
    assert (r2["next_at"], r2["next_from"]) == ("", "")
    assert "21:00" in p.q(".rem").filter(has_text="Vitamin D").text_content()


def test_interval_counts_from_the_moved_alert_until_a_dose(open_panel):
    p = open_panel("classic")
    p.js("""async () => {
      const el = document.querySelector('dosary-panel');
      const s = JSON.parse(JSON.stringify(el._settings));
      Object.assign(s.reminders.find((x) => x.id === 'r1'), { next_at: '2026-12-09 11:00', next_from: '2026-12-09 10:00' });
      el._apply(await el._api('PUT', 'settings', s));
    }""")
    p.tab("reminders")
    assert "19:00" in p.q(".rem").filter(has_text="Ibuprofen syrup").text_content()
    p.js("""async () => {
      const el = document.querySelector('dosary-panel');
      el._apply(await el._api('POST', 'entries', { person: 'Mia', medication: 'Ibuprofen syrup', taken_at: '2026-12-09 11:30', status: 'taken' }));
    }""")
    p.page.wait_for_timeout(200)
    assert "19:30" in p.q(".rem").filter(has_text="Ibuprofen syrup").text_content()


def test_next_alert_time_must_be_in_the_future(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    writes = len(p.writes())
    p.click('button[data-editrem="r2"]')
    p.q("#rNext").fill("2026-12-09T08:00")
    p.click("#addReminder")
    assert len(p.writes()) == writes and "future" in p.toast()


def test_cancel_reminder_edit(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("reminders")
    writes = len(p.writes())
    p.click('button[data-editrem="r2"]')
    p.q("#rTimes").fill("10:00")
    p.click("#cancelRem")
    assert len(p.writes()) == writes
    assert p.q("#rTimes").input_value() == "" and p.count(".rem.editing") == 0


def test_times_can_be_typed_without_a_colon(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.q("#rPerson").select_option("Anna")
    p.q("#rMed").select_option("Vitamin D")
    p.q("#rTimes").fill("7.30 730, 7h30 1215 20")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    added = [r for r in p.last()[2]["reminders"] if r["person"] == "Anna" and r["medication"] == "Vitamin D"]
    assert added[0]["times"] == ["07:30", "12:15", "20:00"]


def test_times_help(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("reminders")
    p.click("#newRem")
    assert p.q("#rTimes").get_attribute("inputmode") == "decimal"
    assert not p.visible("#help-times")
    p.click('button.help[data-help="times"]')
    assert p.visible("#help-times") and "730" in p.q("#help-times").text_content()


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
    tops = p.js("() => [...document.querySelector('dosary-panel').shadowRoot.querySelectorAll('#tab-reminders .split > :not(.new-rem)')].map((x) => Math.round(x.getBoundingClientRect().top))")
    assert len(set(tops)) == 1


def test_reminder_end_date_and_time(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r1"]')
    p.q("#rUntil").fill("2026-12-10")
    p.q("#rUntilTime").fill("17:00")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r = [x for x in p.last()[2]["reminders"] if x["id"] == "r1"][0]
    assert r["ends_at"] == "2026-12-10 17:00" and r["until"] == ""


def test_reminder_end_date_only(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r3"]')
    p.q("#rUntil").fill("2026-12-10")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r = [x for x in p.last()[2]["reminders"] if x["id"] == "r3"][0]
    assert r["until"] == "" and r["ends_at"] == "2026-12-10 23:59"


def test_reminder_end_time_needs_a_date(open_panel):
    p = open_panel("classic")
    p.tab("reminders")
    p.click('button[data-editrem="r3"]')
    p.q("#rUntilTime").fill("17:00")
    p.click("#addReminder")
    p.page.wait_for_timeout(200)
    assert p.writes() == [] and "end date" in p.toast()


def test_editing_shows_the_saved_end(open_panel):
    p = open_panel("classic")
    p.el("(el._data.settings.reminders.find((r) => r.id === 'r1').ends_at = '2026-12-10 17:00', true)")
    p.tab("reminders")
    p.click('button[data-editrem="r1"]')
    assert p.q("#rUntil").input_value() == "2026-12-10" and p.q("#rUntilTime").input_value() == "17:00"
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    r = [x for x in p.last()[2]["reminders"] if x["id"] == "r1"][0]
    assert r["ends_at"] == "2026-12-10 17:00"


@pytest.mark.parametrize("end,expected", [("2026-12-09 21:00", "21:00"), ("2026-12-09 20:59", None)])
def test_dose_at_the_end_time_is_the_last_one(open_panel, end, expected):
    p = open_panel("classic")
    nxt = p.el(f"""(() => {{ const r = el._data.settings.reminders.find((x) => x.id === 'r2'); r.ends_at = '{end}';
        const d = el._nextDue(r); return d ? String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') : null; }})()""")
    assert nxt == expected



def test_end_date_only_is_shown_as_a_date(open_panel):
    p = open_panel("classic")
    p.el("(el._data.settings.reminders.find((r) => r.id === 'r1').ends_at = '2026-12-10 23:59', el._renderReminders(), true)")
    p.tab("reminders")
    assert "until 10 Dec" in p.q('.rem:has(button[data-editrem="r1"])').text_content()
    p.click('button[data-editrem="r1"]')
    assert p.q("#rUntil").input_value() == "2026-12-10" and p.q("#rUntilTime").input_value() == ""


def test_interval_reminder_stops_at_the_end_of_the_day(open_panel):
    p = open_panel("classic")
    nxt = p.el("""(() => { const r = el._data.settings.reminders.find((x) => x.id === 'r1'); r.ends_at = '2026-12-09 23:59';
        el._data.entries.push({ id: 'zz', person: 'Mia', medication: 'Ibuprofen syrup', taken_at: '2026-12-09 11:30', status: 'taken' });
        const a = el._nextDue(r); r.ends_at = '2026-12-09 19:00'; const b = el._nextDue(r);
        el._data.entries.push({ id: 'zz2', person: 'Mia', medication: 'Ibuprofen syrup', taken_at: '2026-12-09 17:00', status: 'taken' });
        r.ends_at = '2026-12-09 23:59'; const c = el._nextDue(r);
        const f = (d) => d ? String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') : null;
        return [f(a), f(b), f(c)]; })()""")
    assert nxt == ["19:30", None, None]
