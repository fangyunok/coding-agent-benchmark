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
    t = when.time()
    if yesterday and yesterday[0] > yesterday[1] and t < yesterday[1]:
        return True
    if current is None:
        return False
    opens, closes = current
    return t >= opens and (t < closes or closes < opens)
