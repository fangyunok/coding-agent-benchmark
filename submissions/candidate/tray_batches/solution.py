def pack(items, capacity, slots):
    if min(capacity, slots) < 1:
        raise ValueError("invalid tray size")
    result = []
    weight = 0
    for label, mass in items:
        if not 0 < mass <= capacity:
            raise ValueError("invalid mass")
        if not result or weight + mass > capacity or len(result[-1]) == slots:
            result.append([])
            weight = 0
        result[-1].append(label)
        weight += mass
    return result
