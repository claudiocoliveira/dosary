def test_phone_hides_the_form_behind_a_button(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    p.tab("reminders")
    assert not p.visible("#remPanel") and p.visible("#newRem")
    assert p.q("#newRem").text_content().strip() == "Criar Lembrete"
    top = p.q("#reminders").bounding_box()["y"]
    assert top < 300
    p.click("#newRem")
    assert p.visible("#remPanel") and not p.visible("#newRem") and p.visible("#cancelRem")
    assert p.q("#newRem").get_attribute("aria-expanded") == "true"
    p.click("#cancelRem")
    assert not p.visible("#remPanel") and p.visible("#newRem")


def test_saving_closes_the_form(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    p.tab("reminders")
    p.click("#newRem")
    p.q("#rPerson").select_option("Anna")
    p.q("#rMed").select_option("Vitamin D")
    p.q("#rTimes").fill("09:00")
    p.click("#addReminder")
    p.page.wait_for_timeout(300)
    assert not p.visible("#remPanel") and p.visible("#newRem")
    p.click("#newRem")
    assert p.q("#rTimes").input_value() == ""


def test_edit_opens_the_form_and_cancel_closes_it(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    p.tab("reminders")
    p.q("#reminders button[data-editrem]").first.click()
    assert p.visible("#remPanel") and p.q("#remTitle").text_content() != "Novo Lembrete"
    p.click("#cancelRem")
    assert not p.visible("#remPanel")
    assert p.q("#remTitle").text_content() == "Novo Lembrete"


def test_leaving_the_tab_closes_the_form(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    p.tab("reminders")
    p.click("#newRem")
    p.q("#rTimes").fill("09:00")
    p.tab("history")
    p.tab("reminders")
    assert not p.visible("#remPanel") and p.visible("#newRem")


def test_computer_keeps_the_form_open(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.tab("reminders")
    assert p.visible("#remPanel") and not p.visible("#newRem") and not p.visible("#cancelRem")


def test_create_button_floats_like_log_dose(open_panel):
    p = open_panel("a", 390, 844, lang="pt")
    log = p.q(".ha-cta .cta").bounding_box()
    p.tab("reminders")
    btn = p.q("#newRem")
    assert btn.get_attribute("class") == "cta"
    assert p.q(".new-rem").evaluate("(n) => getComputedStyle(n).position") == "sticky"
    box = btn.bounding_box()
    assert abs(box["y"] - log["y"]) < 2 and abs(box["width"] - log["width"]) < 2 and abs(box["height"] - log["height"]) < 2
    nav = p.q("nav").last.bounding_box()
    assert box["y"] + box["height"] <= nav["y"]
