import json

import pytest


def _new(p, times="08:00"):
    p.tab("reminders")
    p.q("#rPerson").select_option("Anna")
    p.q("#rMed").select_option("Vitamin D")
    p.q("#rTimes").fill(times)


def _saved(p):
    p.page.wait_for_timeout(300)
    return [r for r in p.last()[2]["reminders"] if r["person"] == "Anna" and r["medication"] == "Vitamin D"][0]


def _pressed(p, group):
    return [b.get_attribute(group[1]) for b in p.q(f"{group[0]} button[aria-pressed=true]").all()]


def test_mode_and_repeat_chips(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.tab("reminders")
    assert _pressed(p, ("#rModeChips", "data-mode")) == ["times"]
    assert p.q("#rModeChips button").all_text_contents() == ["A horas fixas", "Em intervalos regulares (após a última toma)"]
    assert _pressed(p, ("#rRepeatChips", "data-repeat")) == ["daily"]
    assert not p.visible("#rStartField") and not p.visible("#rDaysBox")
    p.click('#rModeChips button[data-mode="interval"]')
    assert not p.visible("#rRepeatField") and p.visible("#rIntervalField") and p.q("#rMode").input_value() == "interval"
    p.click('#rModeChips button[data-mode="times"]')
    assert p.visible("#rRepeatField") and not p.visible("#rIntervalField")
    for rep, box in (("days", "#rDaysBox"), ("weekdays", "#rWeekBox"), ("monthly", "#rMonthBox")):
        p.click(f'#rRepeatChips button[data-repeat="{rep}"]')
        assert p.visible(box) and p.visible("#rStartField")
        assert p.q("#rStart").input_value() == "2026-12-09"


def test_every_n_days_is_saved_and_previewed(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    _new(p)
    p.click('#rRepeatChips button[data-repeat="days"]')
    p.q("#rEveryDays").fill("3")
    assert p.q("#rDaysBox [data-unit]").text_content() == "dias"
    assert p.q("#rPreview").text_content() == "Próximos avisos: sáb 12/12 08:00 · ter 15/12 08:00 · sex 18/12 08:00"
    p.click("#addReminder")
    r = _saved(p)
    assert (r["repeat"], r["every"], r["starts_on"], r["times"]) == ("days", 3, "2026-12-09", ["08:00"])


def test_weekdays_are_saved_and_shown_in_the_list(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    _new(p)
    p.click('#rRepeatChips button[data-repeat="weekdays"]')
    assert _pressed(p, ("#rWeekdays", "data-wd")) == ["2"]
    p.click('#rWeekdays button[data-wd="2"]')
    p.click('#rWeekdays button[data-wd="0"]')
    p.click('#rWeekdays button[data-wd="3"]')
    p.q("#rEveryWeeks").fill("2")
    assert p.q("#rWeekBox [data-unit]").text_content() == "semanas"
    assert p.q("#rWeekdays button").all_text_contents() == ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    p.click("#addReminder")
    r = _saved(p)
    assert (r["repeat"], r["every"], r["weekdays"]) == ("weekdays", 2, [0, 3])
    assert "Às 08:00 · seg, qui, a cada 2 semanas" in p.q("#reminders").text_content()


def test_weekdays_need_at_least_one_day(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    _new(p)
    p.click('#rRepeatChips button[data-repeat="weekdays"]')
    p.click('#rWeekdays button[aria-pressed=true]')
    before = len(p.writes())
    p.click("#addReminder")
    assert "pelo menos um dia" in p.toast()
    assert len(p.writes()) == before


def test_monthly_on_a_day_and_on_the_nth_weekday(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    _new(p, "09:00")
    p.click('#rRepeatChips button[data-repeat="monthly"]')
    assert p.q("#rMonthDay").input_value() == "9"
    p.q("#rMonthDay").fill("31")
    p.click("#addReminder")
    r = _saved(p)
    assert (r["repeat"], r["month_mode"], r["month_day"], r["every"]) == ("monthly", "day", 31, 1)
    assert "Às 09:00 · dia 31 de cada mês" in p.q("#reminders").text_content()

    p2 = open_panel("classic", 1280, 900, lang="pt")
    _new(p2, "09:00")
    p2.click('#rRepeatChips button[data-repeat="monthly"]')
    p2.q("#rNthWd").select_option("5")
    assert p2.q("#rNth option").all_text_contents() == ["1.º", "2.º", "3.º", "4.º", "último"]
    assert p2.q("#rNthPrefix").text_content() == "No"
    p2.q("#rNthWd").select_option("0")
    assert p2.q("#rNth option").all_text_contents() == ["1.ª", "2.ª", "3.ª", "4.ª", "última"]
    p2.q("#rNth").select_option("-1")
    assert p2.q('input[name="rMonthMode"][value="nth"]').is_checked()
    assert p2.q("#rPreview").text_content().startswith("Próximos avisos: seg 28/12 09:00 · seg 25/1 09:00")
    p2.click("#addReminder")
    r = _saved(p2)
    assert (r["month_mode"], r["nth"], r["nth_weekday"]) == ("nth", -1, 0)
    assert "Às 09:00 · última segunda-feira de cada mês" in p2.q("#reminders").text_content()


@pytest.mark.parametrize("lang,text", [
    ("en", "At 09:00 · first Monday of every month"),
    ("de", "Um 09:00 · am ersten Montag jedes Monats"),
    ("it", "prima domenica di ogni mese"),
])
def test_monthly_text_in_other_languages(open_panel, lang, text):
    p = open_panel("classic", 1280, 900, lang=lang)
    wd = 6 if lang == "it" else 0
    r = {"mode": "times", "times": ["09:00"], "repeat": "monthly", "month_mode": "nth", "nth": 1, "nth_weekday": wd, "every": 1}
    assert text in p.el(f"el._timesText({json.dumps(r)})")


def test_editing_fills_the_repeat_fields(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("""(el._settings.reminders.push({ id: 'w1', person: 'Anna', medication: 'Vitamin D', mode: 'times', times: ['08:00'], enabled: true,
      ends_at: '', until: '', skips: {}, repeat: 'weekdays', every: 2, weekdays: [1, 4], month_mode: 'day', month_day: 1, nth: 1, nth_weekday: 0, starts_on: '2026-12-01' }), el._renderReminders(), true)""")
    p.tab("reminders")
    p.click('button[data-editrem="w1"]')
    assert _pressed(p, ("#rRepeatChips", "data-repeat")) == ["weekdays"]
    assert _pressed(p, ("#rWeekdays", "data-wd")) == ["1", "4"]
    assert p.q("#rEveryWeeks").input_value() == "2" and p.q("#rStart").input_value() == "2026-12-01"
    p.click("#cancelRem")
    assert _pressed(p, ("#rRepeatChips", "data-repeat")) == ["daily"] and not p.visible("#rStartField")


def test_planned_days_follow_the_repeat(open_panel):
    p = open_panel("d", 1280, 900, lang="pt")
    p.el("""(el._settings.reminders = [{ id: 'w1', person: 'Anna', medication: 'Vitamin D', mode: 'times', times: ['08:00'], enabled: true,
      ends_at: '', until: '', skips: {}, repeat: 'weekdays', every: 1, weekdays: [0, 3], month_mode: 'day', month_day: 1, nth: 1, nth_weekday: 0, starts_on: '2026-12-01' }], true)""")
    planned = p.el("el._planned(new Date('2026-12-07T00:00'), new Date('2026-12-21T00:00')).map((x) => x.at.getDate())")
    assert planned == [10, 14, 17]
    nxt = p.el("el._nextDue(el._settings.reminders[0]).toISOString()")
    assert nxt.startswith("2026-12-10")


def test_late_and_missed_follow_the_day_tolerance(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("""(() => { el._settings.reminders = [{ id: 'w1', person: 'Anna', medication: 'Vitamin D', mode: 'times', times: ['11:00'], enabled: true,
      ends_at: '', until: '', skips: {}, repeat: 'weekdays', every: 1, weekdays: [2], month_mode: 'day', month_day: 1, nth: 1, nth_weekday: 0, starts_on: '2026-11-01' }];
      el._data.entries = el._data.entries.filter((e) => e.medication !== 'Vitamin D'); return true; })()""")
    assert p.el("!!el._lateDue(el._settings.reminders[0])")
    p.el("(el._data.entries.push({ id: 'x1', person: 'Anna', medication: 'Vitamin D', taken_at: '2026-12-08 18:00', status: 'taken' }), true)")
    assert p.el("el._lateDue(el._settings.reminders[0])") is None
    p.el("(el._settings.timing = { ...el._timing(), day_tolerance_d: 0 }, true)")
    assert p.el("!!el._lateDue(el._settings.reminders[0])")


def test_day_tolerance_setting(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.tab("settings")
    field = p.q('input[data-timing="day_tolerance_d"]')
    assert field.input_value() == "1"
    field.fill("2.6")
    field.press("Enter")
    field.blur()
    p.page.wait_for_timeout(300)
    assert p.last()[2]["timing"]["day_tolerance_d"] == 3
