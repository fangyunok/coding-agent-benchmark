from collections import Counter


def peak_windows(visits):
    changes = Counter()
    for start, end, size in visits:
        if end <= start or size < 1:
            raise ValueError("invalid visit")
        changes[start] += size
        changes[end] -= size

    total = peak = 0
    windows = []
    times = sorted(changes)
    for left, right in zip(times, times[1:]):
        total += changes[left]
        if total > peak:
            peak = total
            windows = [(left, right)]
        elif total == peak:
            if windows and windows[-1][1] == left:
                windows[-1] = (windows[-1][0], right)
            else:
                windows.append((left, right))
    return peak, windows
