from collections import defaultdict
from itertools import pairwise


def peak_windows(visits):
    changes = defaultdict(int)
    for arrival, departure, people in visits:
        if arrival >= departure or people <= 0:
            raise ValueError("invalid interval or group size")
        changes[arrival] += people
        changes[departure] -= people

    # Zero net change cannot split a maximal plateau.
    boundaries = sorted(t for t in changes if changes[t] != 0)
    by_count = defaultdict(list)
    count = 0
    for start, end in pairwise(boundaries):
        count += changes[start]
        by_count[count].append((start, end))
    peak = max(by_count, default=0)
    return peak, by_count[peak]
