LATE = "{ id: 'rl1', person: 'Anna', medication: 'Vitamin D', mode: 'times', times: ['11:30'], interval_h: 0, until: '', ends_at: '', skips: {}, next_at: '', next_from: '', enabled: true }"
SAME = "{ id: 'rs%d', person: '%s', medication: '%s', mode: 'times', times: ['13:00'], interval_h: 0, until: '', ends_at: '', skips: {}, next_at: '', next_from: '', enabled: true }"


def _setup(p, reminders=(), entries=(), timing=None):
    js = "(() => {"
    for r in reminders:
        js += f"el._data.settings.reminders.push({r});"
    for e in entries:
        js += f"el._data.entries.push({e});"
    if timing:
        js += f"el._data.settings.timing = Object.assign({{ fixed_window_h: 2, interval_window_h: 1, interval_tolerance_min: 0 }}, {timing});"
    js += "el._renderHome(); el._renderUpcoming(); return true; })()"
    p.el(js)
    p.page.wait_for_timeout(100)


def _entry(i, person, med, at, status="taken"):
    return f"{{ id: 'x{i}', person: '{person}', medication: '{med}', taken_at: '{at}', status: '{status}', dose_amount: '', dose_unit: '', notes: '', logged_by: 'Tom' }}"


def test_late_fixed_dose_is_on_top(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE])
    card = p.q(".next-card")
    assert "To give now" in card.locator(".lbl").text_content()
    assert card.locator(".big").text_content() == "11:30"
    assert card.locator(".late-tag").text_content() == "Late by 30 min"
    assert "Vitamin D" in card.locator(".nc-item .m").first.text_content()
    assert card.locator(".nc-after").text_content() == "Next: 13:00 · Ibuprofen syrup · Mia"


def test_late_dose_in_todays_list(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE])
    item = p.q(".ha-line li.late")
    assert "Vitamin D · Anna" in item.text_content()
    assert "Late · alert on until 13:30" in item.text_content()


def test_log_now_opens_the_form_filled_in(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE])
    p.click(".next-card .nc-item .go")
    p.page.wait_for_timeout(200)
    assert p.sheet_open()
    assert p.q('#personChips button[data-person="Anna"]').get_attribute("aria-pressed") == "true"
    assert p.q('#medChips button[data-med="Vitamin D"]').get_attribute("aria-pressed") == "true"
    assert p.writes() == []


def test_logged_dose_clears_the_late_one(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE], [_entry(1, "Anna", "Vitamin D", "2026-12-09 11:50")])
    assert p.count(".next-card .late-tag") == 0
    assert "13:00" == p.q(".next-card .big").text_content()


def test_dose_given_before_the_time_counts(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE], [_entry(1, "Anna", "Vitamin D", "2026-12-09 10:00")])
    assert p.count(".next-card .late-tag") == 0 and p.count(".ha-line li.late") == 0


def test_window_from_settings_and_not_logged(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE], [_entry(1, "Anna", "Vitamin D", "2026-12-08 11:30")], "{ fixed_window_h: 0.5 }")
    assert p.count(".next-card .late-tag") == 0
    missed = p.q(".ha-line li.missed").filter(has_text="Vitamin D · Anna")
    assert missed.count() == 1 and "Not logged" in missed.text_content()


def test_first_time_is_not_shown_as_not_logged(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE], timing="{ fixed_window_h: 0.5 }")
    assert p.q(".ha-line li.missed").filter(has_text="Vitamin D · Anna").count() == 0


def test_skip_late_alert(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [LATE])
    p.click(".next-card .nc-item .skip")
    p.page.wait_for_timeout(300)
    assert "rl1" in p.last()[1] and p.last()[2]["at"] == "2026-12-09 11:30"


def test_late_interval_dose(open_panel):
    p = open_panel("a", 390, 844)
    p.el("(el._data.entries = el._data.entries.filter((e) => e.person !== 'Mia'), true)")
    _setup(p, entries=[_entry(1, "Mia", "Ibuprofen syrup", "2026-12-09 03:30")])
    card = p.q(".next-card")
    assert card.locator(".big").text_content() == "11:30"
    assert "Ibuprofen syrup" in card.locator(".nc-item .m").first.text_content()
    assert "19:30" not in p.q(".ha-line").text_content()


def test_interval_alert_window_from_settings(open_panel):
    p = open_panel("a", 390, 844)
    p.el("(el._data.entries = el._data.entries.filter((e) => e.person !== 'Mia'), true)")
    _setup(p, entries=[_entry(1, "Mia", "Ibuprofen syrup", "2026-12-09 03:30")], timing="{ interval_window_h: 0.5 }")
    assert p.count(".next-card .late-tag") == 0


def test_same_time_doses_together(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [SAME % (1, "Tom", "Paracetamol")])
    card = p.q(".next-card")
    assert "Next doses in 1h" in card.locator(".lbl").text_content()
    assert card.locator(".nc-item").count() == 2
    assert card.locator(".nc-item .skip").count() == 2


def test_more_than_three_at_the_same_time(open_panel):
    p = open_panel("a", 390, 844)
    _setup(p, [SAME % (1, "Tom", "Paracetamol"), SAME % (2, "Anna", "Vitamin D"), SAME % (3, "Tom", "Amoxicillin")])
    assert p.count(".next-card .nc-item") == 3
    assert p.q(".next-card .nc-more").text_content() == "See More (1)"
    p.click(".next-card .nc-more")
    assert p.count(".next-card .nc-item") == 4


def test_classic_upcoming_shows_late(open_panel):
    p = open_panel("classic", 1280, 900)
    _setup(p, [LATE])
    first = p.q("#upcomingList .upcoming").first
    assert "late" in first.get_attribute("class") and "Late by 30 min" in first.text_content()


def test_weekly_shows_late(open_panel):
    p = open_panel("d", 1280, 900)
    _setup(p, [LATE])
    assert p.count(".hd-dot.late") == 1 and p.count(".hd-legend i.late") == 1
    assert "To give now" in p.q("#homeNext .lbl").text_content()


def test_by_person_shows_late(open_panel):
    p = open_panel("b", 390, 844)
    _setup(p, [LATE])
    assert "Anna" in p.q(".hb-banner.late").text_content()
    assert "Late since 11:30" in p.q('.hb-card[data-bperson="Anna"] .nx.late').text_content()


def test_step_by_step_shows_late(open_panel):
    p = open_panel("c", 390, 844)
    _setup(p, [LATE])
    assert "Late since 11:30" in p.q('.hc-opt[data-cperson="Anna"]').text_content()
