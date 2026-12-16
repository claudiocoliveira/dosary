from __future__ import annotations

import math
import re
import uuid
from datetime import date, datetime, time, timedelta, tzinfo

from .colors import MED_COLORS, pick_color
from .permissions import clean_permissions

DATE_FMT = "%Y-%m-%d %H:%M"
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
SERVICE_RE = re.compile(r"^[a-z0-9_]+$")
HIDDEN_NOTIFY = ("notify", "send_message", "persistent_notification")
SOUND_RE = re.compile(r"^[A-Za-z0-9 ._()-]{1,100}$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
MAX_NAME = 80
LANGUAGE_CHOICES = ("auto", "de", "en", "es", "fr", "it", "pt")
STATUSES = ("taken", "skipped")
MAX_NOTES = 200
TIMING_DEFAULTS = {"fixed_window_h": 2.0, "interval_window_h": 1.0, "interval_tolerance_min": 0, "day_tolerance_d": 1}
TIMING_LIMITS = {"fixed_window_h": (0.5, 6.0), "interval_window_h": (0.5, 6.0), "interval_tolerance_min": (0, 60), "day_tolerance_d": (0, 7)}
TIMING_INTS = ("interval_tolerance_min", "day_tolerance_d")
REPEATS = ("daily", "days", "weekdays", "monthly")
EVERY_MAX = {"daily": 1, "days": 365, "weekdays": 52, "monthly": 24}
NTHS = (1, 2, 3, 4, -1)
DAY_END = "23:59"
DOSE_UNITS = ("mg", "g", "mcg", "ml", "drops", "tablets", "capsules", "sachets", "puffs", "suppositories", "patches", "ampoules", "sprays", "iu")


class InvalidInput(ValueError):
    def __init__(self, key: str) -> None:
        super().__init__(key)
        self.key = key


def _name(value) -> str:
    return str(value or "").strip()[:MAX_NAME]


def same(a: str, b: str) -> bool:
    return a.casefold() == b.casefold()


def _num(value, low: float, high: float) -> float:
    try:
        n = float(value)
    except (TypeError, ValueError):
        return 0
    if n < low or n > high:
        return 0
    return int(n) if n == int(n) else round(n, 2)


def parse_dt(value: str, tz: tzinfo) -> datetime:
    return datetime.strptime(value, DATE_FMT).replace(tzinfo=tz)


def clean_entry(data) -> dict:
    if not isinstance(data, dict):
        raise InvalidInput("bad_request")
    person = _name(data.get("person"))
    medication = _name(data.get("medication"))
    taken_at = str(data.get("taken_at", "")).strip()
    if not person:
        raise InvalidInput("missing_person")
    if not medication:
        raise InvalidInput("missing_medication")
    try:
        datetime.strptime(taken_at, DATE_FMT)
    except ValueError as err:
        raise InvalidInput("bad_datetime") from err
    status = str(data.get("status") or "taken").strip()
    if status not in STATUSES:
        raise InvalidInput("bad_request")
    if status == "skipped":
        amount, unit = "", ""
    else:
        amount, unit = clean_dose(data.get("dose_amount"), data.get("dose_unit"))
    notes = " ".join(str(data.get("notes") or "").split())[:MAX_NOTES]
    return {
        "taken_at": taken_at,
        "person": person,
        "medication": medication,
        "dose_amount": amount,
        "dose_unit": unit,
        "status": status,
        "notes": notes,
    }


def clean_dose(amount, unit) -> tuple[str, str]:
    text = str(amount if amount is not None else "").strip().replace(",", ".")
    if not text:
        return "", ""
    try:
        value = float(text)
    except ValueError as err:
        raise InvalidInput("bad_dose") from err
    if not 0 < value <= 100000:
        raise InvalidInput("bad_dose")
    unit = str(unit or "").strip()
    if unit not in DOSE_UNITS:
        raise InvalidInput("bad_dose")
    amount_text = f"{value:.3f}".rstrip("0").rstrip(".")
    return amount_text, unit


def _unique_names(values) -> list[str]:
    out: list[str] = []
    for v in values if isinstance(values, list) else []:
        n = _name(v)
        if n and not any(same(n, o) for o in out):
            out.append(n)
    return sorted(out, key=str.casefold)


MAX_MED_NOTES = 300


def clean_posology(values, people: list[str]) -> list[dict]:
    out: list[dict] = []
    for p in values if isinstance(values, list) else []:
        if not isinstance(p, dict):
            continue
        person = next((x for x in people if same(x, _name(p.get("person")))), None)
        if not person or any(same(person, x["person"]) for x in out):
            continue
        try:
            amount, unit = clean_dose(p.get("amount"), p.get("unit"))
        except InvalidInput:
            continue
        if amount:
            out.append({"person": person, "amount": amount, "unit": unit})
    return sorted(out, key=lambda x: x["person"].casefold())


def _clean_medications(values, people: list[str] | None = None) -> list[dict]:
    meds: list[dict] = []
    for m in values if isinstance(values, list) else []:
        if isinstance(m, str):
            m = {"name": m}
        if not isinstance(m, dict):
            continue
        name = _name(m.get("name"))
        if not name or any(same(name, x["name"]) for x in meds):
            continue
        meds.append({
            "name": name,
            "min_interval_h": _num(m.get("min_interval_h"), 0, 168),
            "max_per_day": int(_num(m.get("max_per_day"), 0, 50)),
            "color": str(m.get("color") or "").upper() if str(m.get("color") or "").upper() in MED_COLORS else "",
            "notes": str(m.get("notes") or "").strip()[:MAX_MED_NOTES],
            "posology": clean_posology(m.get("posology"), people or []),
        })
    used: list[str] = []
    for m in meds:
        if m["color"] in used:
            m["color"] = ""
        if m["color"]:
            used.append(m["color"])
    for m in meds:
        if not m["color"]:
            m["color"] = pick_color(used)
            if m["color"]:
                used.append(m["color"])
    return sorted(meds, key=lambda x: x["name"].casefold())


def clean_skips(values) -> dict[str, str]:
    out: dict[str, str] = {}
    for user_id, when in (values.items() if isinstance(values, dict) else []):
        user_id, when = str(user_id).strip(), str(when or "").strip()
        if not ID_RE.match(user_id):
            continue
        try:
            datetime.strptime(when, DATE_FMT)
        except ValueError:
            continue
        out[user_id] = when
    return out


def _clean_reminders(values) -> list[dict]:
    reminders: list[dict] = []
    for r in values if isinstance(values, list) else []:
        if not isinstance(r, dict):
            continue
        person = _name(r.get("person"))
        medication = _name(r.get("medication"))
        mode = r.get("mode")
        if not person or not medication or mode not in ("times", "interval"):
            continue
        interval = _num(r.get("interval_h"), 0.25, 168)
        times = sorted({str(t).strip() for t in (r.get("times") or []) if TIME_RE.match(str(t).strip())})
        if mode == "interval" and not interval:
            continue
        if mode == "times" and not times:
            continue
        until = str(r.get("until") or "").strip()
        try:
            if until:
                date.fromisoformat(until)
        except ValueError:
            until = ""
        ends_at = str(r.get("ends_at") or "").strip()
        try:
            if ends_at:
                datetime.strptime(ends_at, DATE_FMT)
        except ValueError:
            ends_at = ""
        if until and not ends_at:
            ends_at = f"{until} {DAY_END}"
        until = ""
        skips = clean_skips(r.get("skips"))
        next_at, next_from = (str(r.get(k) or "").strip() for k in ("next_at", "next_from"))
        try:
            datetime.strptime(next_at, DATE_FMT)
            datetime.strptime(next_from, DATE_FMT)
        except ValueError:
            next_at = next_from = ""
        repeat = clean_repeat(r) if mode == "times" else clean_repeat({})
        rid = str(r.get("id") or "").strip()
        if not ID_RE.match(rid):
            rid = uuid.uuid4().hex[:12]
        reminders.append({
            "id": rid,
            "person": person,
            "medication": medication,
            "mode": mode,
            "interval_h": interval if mode == "interval" else 0,
            "times": times if mode == "times" else [],
            "until": until,
            "ends_at": ends_at,
            "skips": skips,
            "next_at": next_at,
            "next_from": next_from,
            "from_entry": str(r.get("from_entry") or "") if ID_RE.match(str(r.get("from_entry") or "")) else "",
            "enabled": bool(r.get("enabled", True)),
            **repeat,
        })
    return reminders


def _int(value, low: int, high: int, default: int) -> int:
    try:
        n = int(float(str(value).replace(",", ".")))
    except (TypeError, ValueError):
        return default
    return min(max(n, low), high)


def clean_repeat(r: dict) -> dict:
    repeat = r.get("repeat") if r.get("repeat") in REPEATS else "daily"
    weekdays = sorted({w for w in (r.get("weekdays") or []) if isinstance(w, int) and not isinstance(w, bool) and 0 <= w <= 6})
    if repeat == "weekdays" and not weekdays:
        repeat = "daily"
    starts_on = str(r.get("starts_on") or "").strip()
    try:
        date.fromisoformat(starts_on)
    except ValueError:
        starts_on = date.today().isoformat() if repeat != "daily" else ""
    nth = r.get("nth") if r.get("nth") in NTHS else 1
    return {
        "repeat": repeat,
        "every": _int(r.get("every"), 1, EVERY_MAX[repeat], 1),
        "weekdays": weekdays if repeat == "weekdays" else [],
        "month_mode": "nth" if r.get("month_mode") == "nth" else "day",
        "month_day": _int(r.get("month_day"), 1, 31, 1),
        "nth": nth,
        "nth_weekday": _int(r.get("nth_weekday"), 0, 6, 0),
        "starts_on": starts_on,
    }


def occurs_on(reminder: dict, day: date) -> bool:
    if reminder.get("mode") != "times":
        return True
    start = None
    if reminder.get("starts_on"):
        try:
            start = date.fromisoformat(reminder["starts_on"])
        except ValueError:
            start = None
    if start and day < start:
        return False
    repeat = reminder.get("repeat", "daily")
    if repeat == "daily" or start is None:
        return True
    every = max(1, int(reminder.get("every") or 1))
    days = (day - start).days
    if repeat == "days":
        return days % every == 0
    if repeat == "weekdays":
        if day.weekday() not in (reminder.get("weekdays") or []):
            return False
        return ((days + start.weekday()) // 7) % every == 0
    if repeat == "monthly":
        months = (day.year - start.year) * 12 + day.month - start.month
        if months % every:
            return False
        last = (date(day.year + (day.month == 12), day.month % 12 + 1, 1) - timedelta(days=1)).day
        if reminder.get("month_mode") == "nth":
            if day.weekday() != reminder.get("nth_weekday", 0):
                return False
            nth = reminder.get("nth", 1)
            return day.day + 7 > last if nth == -1 else (day.day - 1) // 7 + 1 == nth
        return day.day == min(int(reminder.get("month_day") or 1), last)
    return True


def is_multi_day(reminder: dict) -> bool:
    return reminder.get("mode") == "times" and reminder.get("repeat", "daily") != "daily"


def _previous_due(reminder: dict, due: datetime) -> datetime | None:
    for back in range(0, 800):
        day = due.date() - timedelta(days=back)
        if not occurs_on(reminder, day):
            continue
        for t in sorted(reminder["times"], reverse=True):
            hh, mm = (int(x) for x in t.split(":"))
            at = datetime.combine(day, time(hh, mm), tzinfo=due.tzinfo)
            if at < due:
                return at
    return None


def taken_from(reminder: dict, due: datetime, timing: dict) -> datetime:
    window = timedelta(hours=window_hours(reminder, timing))
    if not is_multi_day(reminder):
        return due - window
    lower = due - max(window, timedelta(days=timing.get("day_tolerance_d", 1)))
    prev = _previous_due(reminder, due)
    if prev is not None and prev + (due - prev) / 2 > lower:
        lower = prev + (due - prev) / 2
    return lower


def clean_timing(raw) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    out = {}
    for key, default in TIMING_DEFAULTS.items():
        low, high = TIMING_LIMITS[key]
        try:
            value = float(str(raw.get(key, default)).replace(",", "."))
        except ValueError:
            value = default
        if not math.isfinite(value):
            value = default
        value = min(max(value, low), high)
        out[key] = int(round(value)) if key in TIMING_INTS else round(value * 4) / 4
    return out


def clean_user_languages(raw) -> dict[str, dict[str, str]]:
    if not isinstance(raw, dict):
        return {}
    out: dict[str, dict[str, str]] = {}
    for uid, value in raw.items():
        uid = str(uid).strip()
        if not uid or len(uid) > 64 or not isinstance(value, dict):
            continue
        choice = value.get("choice") if value.get("choice") in LANGUAGE_CHOICES else "auto"
        detected = value.get("detected") if value.get("detected") in LANGUAGE_CHOICES[1:] else ""
        out[uid] = {"choice": choice, "detected": detected}
    return out


def clean_settings(raw) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    ios_sound = str(raw.get("ios_sound") or "").strip()
    if not SOUND_RE.match(ios_sound):
        ios_sound = ""
    notify = raw.get("notify")
    notify = sorted({str(s) for s in notify if SERVICE_RE.match(str(s)) and str(s) not in HIDDEN_NOTIFY}) if isinstance(notify, list) else []
    return {
        "alarm_mode": bool(raw.get("alarm_mode", True)),
        "timing": clean_timing(raw.get("timing")),
        "ios_sound": ios_sound,
        "notify": notify,
        "people": (people := _unique_names(raw.get("people"))),
        "medications": _clean_medications(raw.get("medications"), people),
        "reminders": _clean_reminders(raw.get("reminders")),
        "permissions": clean_permissions(raw.get("permissions")),
        "user_languages": clean_user_languages(raw.get("user_languages")),
        "person_info": clean_person_info(raw.get("person_info"), people),
    }


AVATAR_RE = re.compile(r"^data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$")
AVATAR_MAX = 300_000


def clean_avatar(value) -> str:
    value = str(value or "")
    return value if len(value) <= AVATAR_MAX and AVATAR_RE.match(value) else ""


def clean_person_info(raw, people: list[str]) -> dict[str, dict[str, str]]:
    if not isinstance(raw, dict):
        return {}
    out: dict[str, dict[str, str]] = {}
    for key, info in raw.items():
        name = next((p for p in people if same(p, str(key))), None)
        if not name or not isinstance(info, dict):
            continue
        item = {"avatar": clean_avatar(info.get("avatar")), "user_id": str(info.get("user_id") or "")[:64]}
        if item["avatar"] or item["user_id"]:
            out[name] = item
    return out


def ensure_names(settings: dict, person: str, medication: str) -> bool:
    changed = False
    if not any(same(person, p) for p in settings["people"]):
        settings["people"].append(person)
        settings["people"].sort(key=str.casefold)
        changed = True
    if not any(same(medication, m["name"]) for m in settings["medications"]):
        settings["medications"].append({"name": medication, "min_interval_h": 0, "max_per_day": 0})
        settings["medications"].sort(key=lambda x: x["name"].casefold())
        changed = True
    return changed


def doses_for(
    entries: list[dict], person: str, medication: str, tz: tzinfo, include_skipped: bool = False
) -> list[datetime]:
    out = []
    for e in entries:
        if not include_skipped and e.get("status", "taken") == "skipped":
            continue
        if same(e.get("person", ""), person) and same(e.get("medication", ""), medication):
            try:
                out.append(parse_dt(e["taken_at"], tz))
            except (KeyError, ValueError):
                continue
    return sorted(out)


def next_override(reminder: dict, doses: list[datetime], tz) -> tuple[datetime, datetime] | None:
    if not reminder.get("next_at") or not reminder.get("next_from"):
        return None
    try:
        at = parse_dt(reminder["next_at"], tz)
        since = parse_dt(reminder["next_from"], tz)
    except ValueError:
        return None
    if any(d >= since for d in doses):
        return None
    return at, since


def window_hours(reminder: dict, timing: dict) -> float:
    return timing["interval_window_h"] if reminder.get("mode") == "interval" else timing["fixed_window_h"]


def interval_anchor(doses: list[datetime], step: timedelta, tolerance: timedelta) -> datetime | None:
    anchor = None
    for d in doses:
        if anchor is not None and abs(d - (anchor + step)) <= tolerance:
            anchor = anchor + step
        else:
            anchor = d
    return anchor


def pending_alerts(
    reminder: dict,
    doses: list[datetime],
    now: datetime,
    timing: dict,
    repeat_min: float,
) -> list[tuple[datetime, int]]:
    if not reminder.get("enabled", True):
        return []
    window_h = window_hours(reminder, timing)
    override = next_override(reminder, doses, now.tzinfo)
    if override:
        at, since = override
        if at <= now < at + timedelta(hours=window_h):
            return [(at, 1 if now >= at + timedelta(minutes=repeat_min) else 0)]
        if reminder["mode"] == "interval":
            return _scheduled_alerts(reminder, [at], now, timing, repeat_min)
        regular = _scheduled_alerts(reminder, doses, now, timing, repeat_min)
        return [(due, stage) for due, stage in regular if not since <= due <= at]
    return _scheduled_alerts(reminder, doses, now, timing, repeat_min)


def _scheduled_alerts(
    reminder: dict,
    doses: list[datetime],
    now: datetime,
    timing: dict,
    repeat_min: float,
) -> list[tuple[datetime, int]]:
    until = reminder.get("until")
    if until:
        try:
            if now.date() > date.fromisoformat(until):
                return []
        except ValueError:
            pass
    ends_at = None
    if reminder.get("ends_at"):
        try:
            ends_at = parse_dt(reminder["ends_at"], now.tzinfo)
        except ValueError:
            ends_at = None

    window = timedelta(hours=window_hours(reminder, timing))
    dues: list[datetime] = []

    if reminder["mode"] == "interval":
        past = [d for d in doses if d <= now]
        if not past:
            return []
        step = timedelta(hours=reminder["interval_h"])
        due = interval_anchor(past, step, timedelta(minutes=timing["interval_tolerance_min"])) + step
        if due + window <= now:
            due += step * (math.floor((now - window - due) / step) + 1)
        if due <= now < due + window:
            dues.append(due)
    else:
        for offset in (-1, 0):
            day = now.date() + timedelta(days=offset)
            if not occurs_on(reminder, day):
                continue
            for t in reminder["times"]:
                hh, mm = (int(x) for x in t.split(":"))
                due = datetime.combine(day, time(hh, mm), tzinfo=now.tzinfo)
                if not (due <= now < due + window):
                    continue
                if any(taken_from(reminder, due, timing) <= d <= now for d in doses):
                    continue
                dues.append(due)

    if ends_at is not None:
        dues = [d for d in dues if d <= ends_at]
    return [(due, 1 if now >= due + timedelta(minutes=repeat_min) else 0) for due in dues]


def clean_reminder_request(raw) -> tuple[float, float] | None:
    if not raw:
        return None
    if not isinstance(raw, dict):
        raise InvalidInput("bad_reminder")
    interval = _num(raw.get("interval_h"), 0.25, 168)
    days = _num(raw.get("days"), 0.25, 365)
    if not interval or not days:
        raise InvalidInput("bad_reminder")
    return interval, days


def reminder_from_dose(entry: dict, interval: float, days: float) -> dict:
    start = datetime.strptime(entry["taken_at"], DATE_FMT)
    last = math.ceil(round(days * 24 / interval, 6)) - 1
    return {
        "id": uuid.uuid4().hex[:12],
        "person": entry["person"],
        "medication": entry["medication"],
        "mode": "interval",
        "interval_h": interval,
        "times": [],
        "until": "",
        "ends_at": (start + timedelta(hours=interval * last)).strftime(DATE_FMT),
        "enabled": True,
        "from_entry": entry.get("id", ""),
    }


def follow_edited_dose(reminders: list[dict], old: dict, new: dict) -> int:
    try:
        before = datetime.strptime(old["taken_at"], DATE_FMT)
        after = datetime.strptime(new["taken_at"], DATE_FMT)
    except (KeyError, ValueError):
        return 0
    changed = 0
    for r in reminders:
        if r.get("mode") != "interval" or not r.get("ends_at"):
            continue
        if r.get("from_entry"):
            linked = r["from_entry"] == old.get("id")
        else:
            try:
                span = datetime.strptime(r["ends_at"], DATE_FMT) - before
            except ValueError:
                continue
            linked = (same(r["person"], old["person"]) and same(r["medication"], old["medication"])
                      and span.total_seconds() > 0 and span.total_seconds() % 86400 == 0)
        if not linked:
            continue
        end = datetime.strptime(r["ends_at"], DATE_FMT) + (after - before)
        r["ends_at"] = end.strftime(DATE_FMT)
        r["person"], r["medication"] = new["person"], new["medication"]
        r["from_entry"] = old.get("id", "")
        changed += 1
    return changed
