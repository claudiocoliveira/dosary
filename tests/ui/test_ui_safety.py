def test_non_admin_cannot_merge_people(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt", perms="log")
    before = len(p.writes())
    p.el("""(() => { const i = document.createElement('input'); i.dataset.pname = 'Mia'; i.value = 'anna';
      el.shadowRoot.appendChild(i); el._onPeopleChange({ target: i }); window.__i = i; return true; })()""")
    p.page.wait_for_timeout(200)
    assert not p.visible("#dialog")
    assert "Só um administrador" in p.toast() and "Anna" in p.toast()
    assert p.el("window.__i.value") == "Mia"
    assert len(p.writes()) == before


def test_admin_is_still_asked_to_merge(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.settings("people")
    p.click('[data-personopen="Mia"]')
    p.q('input[data-pname="Mia"]').fill("anna")
    p.q('input[data-pname="Mia"]').press("Enter")
    assert p.visible("#dialog")


def test_storage_banner_explains_the_read_only_mode(open_panel):
    p = open_panel("classic", 390, 844, lang="pt")
    assert not p.visible("#storageBanner")
    p.el("""(el._checkStorage([{ file: 'doses.csv', kind: 'lines', lines: [3, 7], count: 2, backup: 'doses.csv.20261218-101500.bak' },
      { file: 'settings.json', kind: 'unreadable', lines: [], count: 0, backup: 'settings.json.20261218-101500.bak' }]), true)""")
    banner = p.q("#storageBanner")
    assert p.visible("#storageBanner") and banner.get_attribute("role") == "alert"
    text = banner.text_content()
    assert "só de leitura" in text and "2 linha(s)" in text and "linhas 3, 7" in text
    assert "doses.csv.20261218-101500.bak" in text and "settings.json não pôde ser lido" in text
    assert "Recarregar" in text
    assert p.el("el.$('storageBanner').scrollWidth <= el.$('storageBanner').clientWidth + 1")
    p.el("(el._checkStorage([]), true)")
    assert not p.visible("#storageBanner")


def test_server_refusal_is_shown(open_panel):
    p = open_panel("classic", 1280, 900, lang="pt")
    p.el("""(() => { const orig = el._api.bind(el); el._api = async (m, path, body) => { if (m !== 'GET') { const e = new Error(el.t('errors.storage_damaged')); e.status = 409; throw e; } return orig(m, path, body); }; return true; })()""")
    p.click('#personChips button[data-person="Anna"]')
    p.click('#medChips button[data-med="Vitamin D"]')
    p.q("#amount").fill("1")
    p.click("#save")
    p.page.wait_for_timeout(300)
    assert "protegidos contra alterações" in p.toast()
