from __future__ import annotations

PERMS = ("log", "history", "meds", "reminders", "alerts")
ALL = ("admin", *PERMS)
DEFAULT = ("log", "alerts")


def clean_permissions(raw) -> dict[str, list[str]]:
    if not isinstance(raw, dict):
        return {}
    out: dict[str, list[str]] = {}
    for uid, perms in raw.items():
        uid = str(uid).strip()
        if not uid or len(uid) > 64 or not isinstance(perms, list):
            continue
        out[uid] = [p for p in ALL if p in perms]
    return out


def effective(perms_map: dict, user_id: str, active_ids: set[str], ha_admin_ids: set[str]) -> set[str]:
    if user_id in ha_admin_ids:
        return set(ALL)
    perms = set(perms_map.get(user_id, DEFAULT))
    return set(ALL) if "admin" in perms else perms


def has_admin(perms_map: dict, active_ids: set[str], ha_admin_ids: set[str] = frozenset()) -> bool:
    return bool(ha_admin_ids & active_ids) or any("admin" in perms_map.get(uid, ()) for uid in active_ids)


def initial(users: list[tuple[str, bool]]) -> dict[str, list[str]]:
    return {uid: ["admin"] if is_admin else list(PERMS) for uid, is_admin in users}


def _reminders_core(reminders: list[dict]) -> list[dict]:
    return [{k: v for k, v in r.items() if k != "skips"} for r in reminders]


def settings_change_error(old: dict, new: dict, perms: set[str], own_services: set[str]) -> str | None:
    if "admin" in perms:
        return None
    for key in ("language", "alarm_mode", "ios_sound", "people"):
        if old.get(key) != new.get(key):
            return "forbidden"
    if old.get("medications") != new.get("medications") and "meds" not in perms:
        return "forbidden"
    if _reminders_core(old.get("reminders", [])) != _reminders_core(new.get("reminders", [])) and "reminders" not in perms:
        return "forbidden"
    changed = set(old.get("notify", [])) ^ set(new.get("notify", []))
    if changed and ("alerts" not in perms or not changed <= own_services):
        return "forbidden"
    return None
