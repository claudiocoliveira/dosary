"""Validation and reminder rules, with no Home Assistant dependencies."""

from __future__ import annotations

import re
import uuid
from datetime import date, datetime, time, timedelta, tzinfo

DATE_FMT = "%Y-%m-%d %H:%M"
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
SERVICE_RE = re.compile(r"^[a-z0-9_]+$")
SOUND_RE = re.compile(r"^[A-Za-z0-9 ._()-]{1,100}$")
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
MAX_NAME = 80
LANGUAGE_CHOICES = ("auto", "de", "en", "es", "fr", "it", "pt")
STATUSES = ("taken", "skipped")
MAX_NOTES = 200
DOSE_UNITS = ("mg", "g", "mcg", "ml", "drops", "tablets", "capsules", "sachets", "puffs", "iu")


class InvalidInput(ValueError):
    """Raised with a translation key describing what is wrong."""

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
    """Validate a dose entry sent by the panel."""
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
    """Dose is optional. When given, it needs a positive number and a known unit."""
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


def _clean_medications(values) -> list[dict]:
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
        })
    return sorted(meds, key=lambda x: x["name"].casefold())


def clean_skips(values) -> dict[str, str]:
    """Skipped alerts per Home Assistant account: {user id: "YYYY-MM-DD HH:MM" of the skipped alert}."""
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
        skips = clean_skips(r.get("skips"))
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
            "from_entry": str(r.get("from_entry") or "") if ID_RE.match(str(r.get("from_entry") or "")) else "",
            "enabled": bool(r.get("enabled", True)),
        })
    return reminders


def clean_settings(raw) -> dict:
    """Validate and normalise the settings."""
    raw = raw if isinstance(raw, dict) else {}
    language = raw.get("language") if raw.get("language") in LANGUAGE_CHOICES else "auto"
    ios_sound = str(raw.get("ios_sound") or "").strip()
    if not SOUND_RE.match(ios_sound):
        ios_sound = ""
    notify = raw.get("notify")
    notify = sorted({str(s) for s in notify if SERVICE_RE.match(str(s))}) if isinstance(notify, list) else []
    return {
        "language": language,
        "alarm_mode": bool(raw.get("alarm_mode", True)),
        "ios_sound": ios_sound,
        "notify": notify,
        "people": _unique_names(raw.get("people")),
        "medications": _clean_medications(raw.get("medications")),
        "reminders": _clean_reminders(raw.get("reminders")),
    }


def ensure_names(settings: dict, person: str, medication: str) -> bool:
    """Add a new person/medication to the lists. Returns True if anything changed."""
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
    """Times of the doses for one person and medication.

    With include_skipped, doses marked as not taken count too: for reminders a skipped dose is
    handled, so the next alert is scheduled from it and its own alert is not repeated.
    """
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


def pending_alerts(
    reminder: dict,
    doses: list[datetime],
    now: datetime,
    window_h: float,
    tolerance_h: float,
    repeat_min: float,
) -> list[tuple[datetime, int]]:
    """Return (due time, stage) for alerts that should be sent for a reminder.

    stage 0 = it is time; stage 1 = still not logged after repeat_min minutes.
    """
    if not reminder.get("enabled", True):
        return []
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

    window = timedelta(hours=window_h)
    dues: list[datetime] = []

    if reminder["mode"] == "interval":
        past = [d for d in doses if d <= now]
        if not past:
            return []
        step = timedelta(hours=reminder["interval_h"])
        due = past[-1] + step
        # A dose logged late (or a missed alert) must not stop the reminders: move on to the
        # next slot of the schedule instead of waiting for a new dose to be logged.
        while due + window <= now:
            due += step
        if due <= now < due + window:
            dues.append(due)
    else:
        tolerance = timedelta(hours=tolerance_h)
        for offset in (-1, 0):
            day = now.date() + timedelta(days=offset)
            for t in reminder["times"]:
                hh, mm = (int(x) for x in t.split(":"))
                due = datetime.combine(day, time(hh, mm), tzinfo=now.tzinfo)
                if not (due <= now < due + window):
                    continue
                if any(due - tolerance <= d <= now for d in doses):
                    continue
                dues.append(due)

    if ends_at is not None:
        dues = [d for d in dues if d < ends_at]
    return [(due, 1 if now >= due + timedelta(minutes=repeat_min) else 0) for due in dues]


def clean_reminder_request(raw) -> tuple[float, float] | None:
    """A reminder asked for while logging a dose: every X hours for N days."""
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
    return {
        "id": uuid.uuid4().hex[:12],
        "person": entry["person"],
        "medication": entry["medication"],
        "mode": "interval",
        "interval_h": interval,
        "times": [],
        "until": "",
        "ends_at": (start + timedelta(days=days)).strftime(DATE_FMT),
        "enabled": True,
        "from_entry": entry.get("id", ""),
    }


def follow_edited_dose(reminders: list[dict], old: dict, new: dict) -> int:
    """A dose was edited: move the "every X hours" reminder that was created with it.

    The next alerts already count from the latest dose, so only the end of the period has to
    follow the new time (and the person or medication, if those changed). Reminders saved
    before they recorded their dose are matched by person, medication and a whole number of
    days between that dose and the end. Returns how many reminders changed.
    """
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
