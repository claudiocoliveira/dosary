import itertools

from dosary.colors import MED_COLORS, STATUS_COLORS, contrast, delta_e, pick_color
from dosary.logic import clean_settings


def test_palette_has_thirty_distinct_colors():
    assert len(MED_COLORS) == 30 and len(set(MED_COLORS)) == 30
    assert min(delta_e(a, b) for a, b in itertools.combinations(MED_COLORS, 2)) >= 10


def test_palette_avoids_status_colors_and_shows_in_both_themes():
    assert min(delta_e(c, s) for c in MED_COLORS for s in STATUS_COLORS) >= 20
    assert min(contrast(c, "#FFFFFF") for c in MED_COLORS) >= 2
    assert min(contrast(c, "#1A2321") for c in MED_COLORS) >= 2


def test_pick_color_is_the_most_different_free_one():
    first = pick_color([])
    second = pick_color([first])
    assert second != first and delta_e(first, second) == max(delta_e(first, c) for c in MED_COLORS if c != first)
    assert pick_color(list(MED_COLORS)) == ""


def meds(*items):
    return clean_settings({"medications": list(items)})["medications"]


def test_colors_are_kept_unique_and_missing_ones_are_assigned():
    a, b, c = meds({"name": "A", "color": MED_COLORS[3]}, {"name": "B", "color": MED_COLORS[3].lower()}, {"name": "C", "color": "#123456"})
    assert a["color"] == MED_COLORS[3]
    assert b["color"] and c["color"] and len({a["color"], b["color"], c["color"]}) == 3
    assert all(m["color"] in MED_COLORS for m in (a, b, c))


def test_existing_medications_get_colors_and_keep_them():
    first = meds("Old", "Older")
    again = clean_settings({"medications": first})["medications"]
    assert [m["color"] for m in again] == [m["color"] for m in first] and all(m["color"] for m in first)


def test_more_than_thirty_medications_leave_the_rest_without_color():
    many = meds(*[f"M{i:02d}" for i in range(32)])
    colors = [m["color"] for m in many]
    assert len({c for c in colors if c}) == 30 and colors.count("") == 2
