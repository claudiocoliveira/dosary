def test_anyone_can_choose_their_language(open_panel):
    p = open_panel("classic", perms="log")
    p.tab("settings")
    p.click('#languageSeg button[data-lang="pt"]')
    p.page.wait_for_timeout(400)
    assert p.last()[:2] == ["PUT", "dosary/language"]
    assert p.last()[2] == {"language": "pt", "detected": "en"}
    assert "Definições" in p.q("nav").text_content()
    assert p.q('#languageSeg button[data-lang="pt"]').get_attribute("aria-pressed") == "true"


def test_language_choice_does_not_change_shared_settings(open_panel):
    p = open_panel("classic")
    p.tab("settings")
    p.click('#languageSeg button[data-lang="de"]')
    p.page.wait_for_timeout(400)
    assert not any(c[1] == "dosary/settings" for c in p.writes())


def test_saved_choice_is_used(open_panel):
    p = open_panel("classic", extra="&mylang=fr")
    assert "Paramètres" in p.q("nav").text_content()


def test_automatic_follows_the_profile_and_is_reported_once(open_panel):
    p = open_panel("classic", lang="it", extra="&detected=")
    p.page.wait_for_timeout(300)
    reported = [c for c in p.writes() if c[1] == "dosary/language"]
    assert reported == [["PUT", "dosary/language", {"language": "auto", "detected": "it"}]]
    assert "Impostazioni" in p.q("nav").text_content()


def test_nothing_is_reported_when_already_known(open_panel):
    p = open_panel("classic", lang="it")
    p.page.wait_for_timeout(300)
    assert not [c for c in p.writes() if c[1] == "dosary/language"]
