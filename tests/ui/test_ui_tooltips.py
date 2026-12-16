def test_weekly_dots_show_their_text_immediately_on_hover(open_panel):
    p = open_panel("d", 1280, 900)
    assert p.count(".hd-dot[title]") == 0
    dot = p.q(".hd-dot[data-edit]").first
    tip = p.q("#tip")
    assert tip.is_hidden()
    dot.hover()
    assert tip.is_visible()
    assert tip.text_content() == dot.get_attribute("data-tip") != ""
    box, d = tip.bounding_box(), dot.bounding_box()
    assert box["y"] + box["height"] <= d["y"] and abs((box["x"] + box["width"] / 2) - (d["x"] + d["width"] / 2)) < 2
    p.page.mouse.move(5, 5)
    assert tip.is_hidden()
    assert p.errors == []


def test_planned_dots_also_have_a_tooltip_and_a_label(open_panel):
    p = open_panel("d", 1280, 900)
    planned = p.q(".hd-dot.plan, .hd-dot.late").first
    assert planned.get_attribute("aria-label")
    planned.hover()
    assert p.q("#tip").text_content() == planned.get_attribute("data-tip")


def test_tooltip_hides_on_click(open_panel):
    p = open_panel("d", 1280, 900)
    p.q(".hd-dot[data-edit]").first.hover()
    p.page.mouse.down()
    assert p.q("#tip").is_hidden()
    p.page.mouse.up()
