def gaps(start, end, loans):
    if end <= start:
        raise ValueError("invalid query interval")
    events = {start: 0, end: 0}
    for a, b in loans:
        if a >= b:
            raise ValueError("invalid loan interval")
        a, b = max(a, start), min(b, end)
        if a < b:
            events[a] = events.get(a, 0) + 1
            events[b] = events.get(b, 0) - 1

    free = []
    active = 0
    previous = start
    for minute, change in sorted(events.items()):
        if not active and previous < minute:
            free.append((previous, minute))
        previous = minute
        active += change
    return free
