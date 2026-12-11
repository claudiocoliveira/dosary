def test_admin_manages_users(open_panel):
    p = open_panel()
    p.settings("users")
    assert p.visible("#sub-users")
    p.click('input[data-uid="u1"][data-perm="admin"]')
    assert p.q('input[data-uid="u1"][data-perm="admin"]').is_checked()
    assert "administrator" in p.toast().lower()
    p.page.wait_for_timeout(300)
    p.click('input[data-uid="u2"][data-perm="admin"]')
    p.page.wait_for_timeout(300)
    assert p.q('input[data-uid="u2"][data-perm="admin"]').is_checked()
    assert p.q('input[data-uid="u2"][data-perm="meds"]').is_disabled()
    p.click('input[data-uid="u3"][data-perm="meds"]')
    p.page.wait_for_timeout(300)
    assert "meds" in p.last()[2]["permissions"]["u3"]
    p.click('input[data-uid="u1"][data-perm="admin"]')
    p.page.wait_for_timeout(300)
    assert not p.visible("#sub-users") and not p.visible('#setSeg button[data-sub="users"]')
    assert p.visible("#sub-general")


def test_log_only_account(open_panel):
    p = open_panel("a", 390, 844, perms="log")
    assert p.visible(".ha-cta .cta") and not p.visible("[data-skip-r]")
    p.click(".ha-cta .cta")
    assert p.count('#personChips [data-person="__other__"]') == 0
    assert p.count('#medChips [data-med="__other__"]') == 0
    assert not p.visible("#remindStep")
    p.click("#sheetClose")
    p.tab("history")
    edits = p.count("#history [data-edit]")
    assert 0 < edits < p.count("#history .dose")
    p.tab("reminders")
    assert not p.visible(".need-reminders") and p.q("input[data-toggle]").first.is_disabled()
    assert not p.visible("button[data-editrem]")
    p.tab("settings")
    assert not p.visible(".need-notify") and not p.visible("#languageSeg")
    assert not p.visible('#setSeg button[data-sub="users"]') and p.visible('#setSeg button[data-sub="people"]')
    p.click('#setSeg button[data-sub="meds"]')
    assert not p.visible("[data-medopen]") and not p.visible("#addMedName")
    p.click('#setSeg button[data-sub="people"]')
    assert p.count("[data-personopen]") == 0 and not p.visible("#addPersonName")


def test_own_alerts_only(open_panel):
    p = open_panel(perms="log,alerts")
    p.tab("settings")
    states = {i.get_attribute("value"): i.is_disabled() for i in p.q("#notifyList input").all()}
    assert states == {"mobile_app_pixel_8": False, "mobile_app_iphone": True}
    assert p.visible("#testNotify")


def test_history_only_account_can_edit_but_not_log(open_panel):
    p = open_panel("classic", 1280, 800, perms="history")
    assert not p.visible("#formPanel")
    p.tab("history")
    assert p.count("#history [data-edit]") == p.count("#history .dose")


def test_linked_account_edits_only_its_own_person(open_panel):
    p = open_panel(perms="log")
    p.js("""async () => {
      const el = document.querySelector('dosary-panel');
      el._apply(await el._api('POST', 'people/update', { name: 'Tom', user_id: 'u1' }));
    }""")
    p.settings("people")
    assert p.count("#peopleSettings [data-personopen]") == 1
    p.click('[data-personopen="Tom"]')
    assert p.count("select[data-pprofile]") == 0 and p.count("[data-rmperson]") == 0
    assert p.visible('button[data-photo="Tom"]')
