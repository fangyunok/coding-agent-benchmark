from datetime import timedelta


def is_open(when, weekly, overrides=None):
    overrides = overrides or {}
    today = when.date()
    previous = today - timedelta(days=1)

    def span(day):
        hours = overrides.get(day, weekly.get(day.weekday()))
        if hours and hours[0] == hours[1]:
            raise ValueError("ambiguous opening hours")
        return hours

    current, yesterday = span(today), span(previous)
    return current is not None and current[0] <= when.time() < current[1]
