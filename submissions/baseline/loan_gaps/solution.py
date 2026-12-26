def gaps(start, end, loans):
    if start >= end or any(a >= b for a, b in loans):
        raise ValueError("empty or reversed interval")
    result = []
    position = start
    for left, right in sorted(loans):
        if left >= end:
            break
        if left > position:
            result.append((position, left))
        position = max(position, right)
    if position < end:
        result.append((position, end))
    return result
