from datetime import datetime

_now = None


def set_now(value):
    global _now
    _now = value


def now():
    return _now or datetime.now().astimezone()


def get_default_time_zone():
    return (_now or datetime.now().astimezone()).tzinfo
