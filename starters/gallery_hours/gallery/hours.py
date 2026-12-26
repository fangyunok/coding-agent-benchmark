def is_open(when, weekly):
    span = weekly.get(when.weekday())
    if span is None:
        return False
    start, close = span
    return start <= when.time() < close
