def _fields(p):
    return {k: p.q(f'#timingSettings input[data-timing="{k}"]').input_value()
            for k in ("fixed_window_h", "interval_window_h", "interval_tolerance_min")}


def _next(p, tolerance, doses):
    return p.el(f"""(() => {{
        el._data.settings.timing = {{ fixed_window_h: 2, interval_window_h: 1, interval_tolerance_min: {tolerance} }};
        el._data.entries = {doses!r}.map((t, i) => ({{ id: 'x' + i, person: 'Mia', medication: 'Ibuprofen syrup', taken_at: t, status: 'taken' }}));
        const r = el._settings.reminders.find((x) => x.id === 'r1');
        const d = el._nextAfterDose(r);
        return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
    }})()""")


def test_admin_sees_the_default_timing(open_panel):
    p = open_panel("classic")
    p.settings("general")
    assert p.visible("#timingSettings")
    assert _fields(p) == {"fixed_window_h": "2", "interval_window_h": "1", "interval_tolerance_min": "0"}


def test_changing_the_tolerance_saves(open_panel):
    p = open_panel("classic")
    p.settings("general")
    p.q('#timingSettings input[data-timing="interval_tolerance_min"]').fill("10")
    p.q('#timingSettings input[data-timing="interval_tolerance_min"]').press("Tab")
    p.page.wait_for_timeout(300)
    assert p.last()[1] == "dosary/settings"
    assert p.last()[2]["timing"] == {"fixed_window_h": 2, "interval_window_h": 1, "interval_tolerance_min": 10, "day_tolerance_d": 1}
    assert "Saved" in p.toast()


def test_values_out_of_range_are_limited(open_panel):
    p = open_panel("classic")
    p.settings("general")
    field = p.q('#timingSettings input[data-timing="fixed_window_h"]')
    field.fill("12")
    field.press("Tab")
    p.page.wait_for_timeout(300)
    assert p.last()[2]["timing"]["fixed_window_h"] == 6
    assert field.input_value() == "6"


def test_only_admins_see_the_timing(open_panel):
    p = open_panel("classic", perms="log,history,meds,reminders,alerts")
    p.settings("general")
    assert not p.visible("#timingSettings")


def test_timing_help(open_panel):
    p = open_panel("classic")
    p.settings("general")
    p.click('button[data-help="timing"]')
    assert p.visible("#help-timing")
    assert "30 minutes" in p.q("#help-timing").text_content()


def test_tolerance_keeps_the_schedule(open_panel):
    p = open_panel("classic")
    assert _next(p, 0, ["2026-12-09 03:30", "2026-12-09 11:36"]) == "19:36"
    assert _next(p, 10, ["2026-12-09 03:30", "2026-12-09 11:36"]) == "19:30"
    assert _next(p, 10, ["2026-12-09 03:30", "2026-12-09 11:25"]) == "19:30"
    assert _next(p, 10, ["2026-12-09 03:30", "2026-12-09 11:50"]) == "19:50"
    assert _next(p, 10, ["2026-12-08 19:30", "2026-12-09 03:38", "2026-12-09 11:38"]) == "19:30"
