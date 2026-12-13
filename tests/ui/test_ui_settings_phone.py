def test_phone_opens_on_the_menu(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("settings")
    assert p.visible("#setMenu") and not p.visible("#setSeg") and not p.visible("#setBack")
    assert not p.visible("#sub-general")
    assert p.q("#subMeds").text_content() == "4 medications"
    assert p.q("#subPeople").text_content() == "3 people"


def test_phone_section_page_and_back(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("settings")
    p.click('#setMenu button[data-sub="people"]')
    assert p.visible("#sub-people") and not p.visible("#setMenu")
    assert p.q("#setTitle").text_content() == "People"
    p.click("#setBackBtn")
    assert p.visible("#setMenu") and not p.visible("#sub-people")


def test_phone_menu_again_when_returning_to_settings(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("meds")
    p.tab("history")
    p.tab("settings")
    assert p.visible("#setMenu")


def test_phone_stays_in_section_after_saving(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("general")
    p.click('#languageSeg button[data-lang="pt"]')
    p.page.wait_for_timeout(400)
    assert p.visible("#sub-general") and not p.visible("#setMenu")
    assert p.q("#setTitle").text_content() == "Geral"


def test_phone_choices_are_a_list(open_panel):
    p = open_panel("a", 390, 844)
    p.settings("general")
    boxes = [b.bounding_box() for b in p.q("#languageSeg button").all()]
    assert len({round(b["x"]) for b in boxes}) == 1
    assert all(b["height"] >= 44 for b in boxes)


def test_phone_users_only_for_admins(open_panel):
    p = open_panel("a", 390, 844, perms="log,meds")
    p.tab("settings")
    assert not p.visible('#setMenu button[data-sub="users"]')
    assert p.visible('#setMenu button[data-sub="meds"]')


def test_desktop_keeps_the_tab_bar(open_panel):
    p = open_panel("classic", 1280, 900)
    p.tab("settings")
    assert p.visible("#setSeg") and not p.visible("#setMenu") and not p.visible("#setBack")
    assert p.visible("#sub-general")


def test_phone_menu_has_an_icon_per_section(open_panel):
    p = open_panel("a", 390, 844)
    p.tab("settings")
    assert p.count("#setMenu button .menu-ico svg") == 4
