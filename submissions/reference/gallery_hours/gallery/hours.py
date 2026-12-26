from datetime import datetime, timedelta


def is_open(when, weekly, overrides=None):
    overrides = {} if overrides is None else overrides
    one_day = timedelta(days=1)
    intervals = []
    for day in (when.date() - one_day, when.date()):
        hours = overrides.get(day, weekly.get(day.weekday()))
        if hours is None:
            continue
        start, stop = (datetime.combine(day, t) for t in hours)
        if start == stop:
            raise ValueError("opening time equals closing time")
        if stop < start:
            stop += one_day
        intervals.append((start, stop))
    return any(a <= when < b for a, b in intervals)
