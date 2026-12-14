PHOTO = "/tmp/dosary-test-photo.png"


def _photo():
    import struct
    import zlib

    width, height = 300, 200
    rows = b"".join(b"\x00" + bytes([40, 160, 120]) * width for _ in range(height))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    with open(PHOTO, "wb") as f:
        f.write(png)
    return PHOTO


def test_medications_edit_shows_the_name_ready_to_type(open_panel):
    p = open_panel()
    p.settings("meds")
    p.click('button[data-medopen="Paracetamol"]')
    assert p.el("el.shadowRoot.activeElement.dataset.medname") == "Paracetamol"
    assert p.count("button[data-rename]") == 0
    p.q("input[data-medname]").fill("Paracetamol 500")
    p.q("input[data-medname]").press("Enter")
    p.page.wait_for_timeout(300)
    assert p.last()[1] == "dosary/medications/rename" and p.last()[2]["to"] == "Paracetamol 500"
    assert "Saved" in p.toast()


def test_medication_merge_asks_first(open_panel):
    p = open_panel()
    p.settings("meds")
    p.click('button[data-medopen="Paracetamol"]')
    p.q("input[data-medname]").fill("vitamin d")
    p.q("input[data-medname]").press("Enter")
    assert p.visible("#dialog")
    p.click("#dialogCancel")
    assert p.q("input[data-medname]").input_value() == "Paracetamol"
    assert not any(c[1] == "dosary/medications/rename" for c in p.writes())


def test_medication_limits_save(open_panel):
    p = open_panel()
    p.settings("meds")
    p.click('button[data-medopen="Vitamin D"]')
    p.q('input[data-k="max_per_day"]').fill("2")
    p.q('input[data-k="max_per_day"]').press("Tab")
    p.page.wait_for_timeout(300)
    vitamin = next(m for m in p.last()[2]["medications"] if m["name"] == "Vitamin D")
    assert p.last()[1] == "dosary/settings" and vitamin["max_per_day"] == 2


def test_add_medication_with_limits(open_panel):
    p = open_panel()
    p.settings("meds")
    p.q("#addMedName").fill("Ibuprofen 400")
    p.q("#addMedMin").fill("6.5")
    p.q("#addMedMax").fill("3")
    p.q("#addMedMax").press("Enter")
    p.page.wait_for_timeout(300)
    added = next(m for m in p.last()[2]["medications"] if m["name"] == "Ibuprofen 400")
    assert (added["min_interval_h"], added["max_per_day"]) == (6.5, 3)
    assert p.q("#addMedMin").input_value() == "" and p.q("#addMedName").input_value() == ""
    assert "6" in p.q("#medSettings .med-item").filter(has_text="Ibuprofen 400").text_content()


def test_add_medication_without_limits(open_panel):
    p = open_panel()
    p.settings("meds")
    p.q("#addMedName").fill("Zinc")
    p.click("#addMed")
    p.page.wait_for_timeout(300)
    added = next(m for m in p.last()[2]["medications"] if m["name"] == "Zinc")
    assert (added["min_interval_h"], added["max_per_day"]) == (0, 0)


def test_medication_search_appears_with_many_medications(open_panel):
    p = open_panel()
    p.settings("meds")
    assert not p.visible("#medSearch")
    for name in ["Aspirin", "Cetirizine", "Omeprazole"]:
        p.q("#addMedName").fill(name)
        p.click("#addMed")
        p.page.wait_for_timeout(150)
    assert p.visible("#medSearch")
    p.q("#medSearch").fill("ceti")
    assert p.q("#medSettings .med-name").all_text_contents() == ["Cetirizine"]
    p.q("#medSearch").fill("zzz")
    assert p.count("#medSettings .med-name") == 0


def test_alert_destinations_use_device_names(open_panel):
    p = open_panel()
    p.tab("settings")
    labels = p.q("#notifyList .check").all_text_contents()
    assert any("Tom's Pixel" in t and "Tom" in t for t in labels)
    assert not any(v in ("notify", "send_message") for v in [i.get_attribute("value") for i in p.q("#notifyList input").all()])


def test_people_editing_photo_and_profile(open_panel):
    p = open_panel()
    p.settings("people")
    assert p.count("#peopleSettings [data-personopen]") == 3
    p.click('[data-personopen="Tom"]')
    p.q('select[data-pprofile="Tom"]').select_option("u1")
    p.page.wait_for_timeout(300)
    assert "Saved" in p.toast()
    assert p.q("#peopleSettings .avatar.pic").first.evaluate("(a) => getComputedStyle(a).backgroundImage").startswith('url("data:image/svg')
    p.q('input[data-pname="Tom"]').fill("Thomas")
    p.q('input[data-pname="Tom"]').press("Tab")
    p.page.wait_for_timeout(300)
    assert p.last()[2] == {"name": "Tom", "new_name": "Thomas", "merge": False}
    with p.page.expect_file_chooser() as chooser:
        p.click('button[data-photo="Thomas"]')
    chooser.value.set_files(_photo())
    p.page.wait_for_timeout(400)
    assert p.visible("#cropScrim")
    box = p.q("#cropCanvas").bounding_box()
    p.page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    p.page.mouse.down()
    p.page.mouse.move(box["x"] + box["width"] / 2 + 40, box["y"] + box["height"] / 2, steps=4)
    p.page.mouse.up()
    p.q("#cropZoom").fill("2")
    p.click("#cropOk")
    p.page.wait_for_timeout(300)
    assert p.last()[2]["avatar"].startswith("data:image/jpeg")
    p.click('button[data-photorm="Thomas"]')
    p.page.wait_for_timeout(300)
    assert p.last()[2] == {"name": "Thomas", "avatar": ""}
    assert p.el("el._picFor('Thomas')").startswith("data:image/svg")
    assert p.errors == []


def test_person_merge_asks_first(open_panel):
    p = open_panel()
    p.settings("people")
    p.click('[data-personopen="Mia"]')
    p.q('input[data-pname="Mia"]').fill("anna")
    p.q('input[data-pname="Mia"]').press("Enter")
    assert p.visible("#dialog")
    p.click("#dialogCancel")
    assert p.q('input[data-pname="Mia"]').input_value() == "Mia"


def test_new_person_with_the_name_of_a_user_offers_the_profile(open_panel):
    p = open_panel()
    p.settings("people")
    p.q("#addPersonName").fill("Leo")
    p.click("#addPerson")
    p.page.wait_for_timeout(300)
    assert p.visible("#dialog") and "Leo" in p.q("#dialogText").text_content()
    p.click("#dialogOk")
    p.page.wait_for_timeout(300)
    assert p.last()[2] == {"name": "Leo", "user_id": "u4"}


def test_users_show_home_assistant_photos(open_panel):
    p = open_panel()
    p.settings("users")
    assert p.count("#usersSettings .avatar.pic") == 1


def test_version_banner(open_panel):
    stale = open_panel(extra="&server=1.0.0&files=1.1.0")
    text = stale.q("#updateBanner").text_content()
    assert stale.visible("#updateBanner") and "1.1.0" in text and "1.0.0" in text
    assert not open_panel(extra="&server=1.1.0&files=1.1.0").visible("#updateBanner")
    assert not open_panel(extra="&server=1.1.0").visible("#updateBanner")
    assert not open_panel().visible("#updateBanner")


def test_medication_edit_closes_when_clicking_outside(open_panel):
    p = open_panel("classic")
    p.settings("meds")
    p.click('button[data-medopen="Paracetamol"]')
    assert p.count("#medSettings .med-item.open") == 1
    p.click('#medSettings input[data-k="max_per_day"]')
    assert p.count("#medSettings .med-item.open") == 1
    p.click("#addMedName")
    assert p.count("#medSettings .med-item.open") == 0


def test_rename_is_saved_when_clicking_outside(open_panel):
    p = open_panel("classic")
    p.settings("meds")
    p.click('button[data-medopen="Vitamin D"]')
    p.q("#medSettings input[data-medname]").fill("Vitamin D3")
    p.click("#setSeg")
    p.page.wait_for_timeout(300)
    assert p.last()[1] == "dosary/medications/rename" and p.last()[2]["to"] == "Vitamin D3"
    assert p.count("#medSettings .med-item.open") == 0


def test_opening_another_medication_switches(open_panel):
    p = open_panel("classic")
    p.settings("meds")
    p.click('button[data-medopen="Paracetamol"]')
    p.click('button[data-medopen="Vitamin D"]')
    assert p.q("#medSettings .med-item.open input[data-medname]").input_value() == "Vitamin D"


def test_person_edit_closes_when_clicking_outside(open_panel):
    p = open_panel("classic")
    p.settings("people")
    p.click('[data-personopen="Mia"]')
    assert p.count("#peopleSettings .med-item.open") == 1
    p.click('#peopleSettings [data-rmperson="Mia"]')
    p.click("#dialogCancel")
    assert p.count("#peopleSettings .med-item.open") == 1
    p.click("#setSeg")
    assert p.count("#peopleSettings .med-item.open") == 0
