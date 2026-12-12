def _log(p, person, medication):
    p.click(f'#personChips button[data-person="{person}"]')
    p.click(f'#medChips button[data-med="{medication}"]')
    p.click("#save")
    p.page.wait_for_timeout(250)


def test_dose_too_soon_asks_before_logging(open_panel):
    p = open_panel("classic")
    _log(p, "Anna", "Paracetamol")
    assert p.visible("#dialog")
    assert "6h" in p.q("#dialogText").text_content()
    p.click("#dialogCancel")
    p.page.wait_for_timeout(200)
    assert p.writes() == []


def test_dose_too_soon_can_be_logged_anyway(open_panel):
    p = open_panel("classic")
    _log(p, "Anna", "Paracetamol")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "POST" and p.last()[2]["person"] == "Anna"


def test_daily_maximum_warns(open_panel):
    p = open_panel("classic")
    p.el("Object.assign(el._data.settings.medications.find((m) => m.name === 'Paracetamol'), { min_interval_h: 0, max_per_day: 2 }) && true")
    _log(p, "Anna", "Paracetamol")
    assert p.visible("#dialog")
    text = p.q("#dialogText").text_content()
    assert "3" in text and "2" in text
    p.click("#dialogCancel")
    p.page.wait_for_timeout(200)
    assert p.writes() == []


def test_medication_without_limits_logs_without_asking(open_panel):
    p = open_panel("classic")
    _log(p, "Mia", "Vitamin D")
    assert not p.visible("#dialog")
    assert p.last()[0] == "POST" and p.last()[2]["medication"] == "Vitamin D"


def test_last_dose_is_suggested(open_panel):
    p = open_panel("classic")
    p.click('#personChips button[data-person="Mia"]')
    p.click('#medChips button[data-med="Ibuprofen syrup"]')
    p.page.wait_for_timeout(150)
    assert p.q("#amount").input_value() == "5"
    assert p.q("#unit").input_value() == "ml"


def test_delete_a_dose_asks_first(open_panel):
    p = open_panel("classic")
    p.tab("history")
    total = p.count("#history .dose")
    p.click("#history button[data-del]")
    assert p.visible("#dialog")
    p.click("#dialogCancel")
    p.page.wait_for_timeout(200)
    assert p.writes() == [] and p.count("#history .dose") == total
    p.click("#history button[data-del]")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.last()[0] == "DELETE" and p.count("#history .dose") == total - 1


def test_export_downloads_only_the_filtered_entries(open_panel):
    p = open_panel("classic")
    p.tab("history")
    p.q("#fMed").select_option("Paracetamol")
    p.page.wait_for_timeout(150)
    with p.page.expect_download() as info:
        p.click("#exportCsv")
    text = open(info.value.path(), encoding="utf-8-sig", newline="").read()
    lines = [line for line in text.split("\r\n") if line]
    assert info.value.suggested_filename.endswith(".csv")
    assert len(lines) == 1 + p.count("#history .dose")
    assert all("Paracetamol" in line for line in lines[1:])
    assert lines[0].count(";") == 8


def test_period_filter(open_panel):
    p = open_panel("classic")
    p.tab("history")
    total = p.count("#history .dose")
    p.q("#fPeriod").select_option("day")
    p.page.wait_for_timeout(150)
    assert p.visible("#fDay")
    assert p.count("#history .dose") < total


def test_remove_medication_asks_first(open_panel):
    p = open_panel("classic")
    p.settings("meds")
    p.click('button[data-medopen="Vitamin D"]')
    p.click('#medSettings button[data-rmmed="Vitamin D"]')
    assert p.visible("#dialog")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    names = [m["name"] for m in p.last()[2]["medications"]]
    assert "Vitamin D" not in names and len(names) == 3


def test_remove_person_asks_first(open_panel):
    p = open_panel("classic")
    p.settings("people")
    p.click('#peopleSettings button[data-personopen="Mia"]')
    p.click('#peopleSettings button[data-rmperson="Mia"]')
    assert p.visible("#dialog")
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.last()[2]["people"] == ["Anna", "Tom"]


def test_alarm_mode_switch_saves(open_panel):
    p = open_panel("classic")
    p.settings("general")
    p.q("#alarmMode").uncheck(force=True)
    p.page.wait_for_timeout(300)
    assert p.last()[1] == "dosary/settings" and p.last()[2]["alarm_mode"] is False


def test_ios_sound_is_checked_and_saved(open_panel):
    p = open_panel("classic")
    p.settings("general")
    p.q("#iosSound").fill("../bad")
    p.click("#saveIosSound")
    assert p.writes() == []
    p.q("#iosSound").fill("chime.caf")
    p.click("#saveIosSound")
    p.page.wait_for_timeout(300)
    assert p.last()[2]["ios_sound"] == "chime.caf"


def test_refresh_reloads(open_panel):
    p = open_panel("classic")
    before = len(p.js("window.__calls"))
    p.click("#refresh")
    p.page.wait_for_timeout(300)
    calls = p.js("window.__calls")[before:]
    assert calls and calls[-1][1] == "dosary/data"
