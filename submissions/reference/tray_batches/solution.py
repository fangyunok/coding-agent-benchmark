def pack(items, capacity, slots):
    if capacity <= 0 or slots <= 0:
        raise ValueError("limits must be positive")
    trays = []
    current = []
    remaining = capacity
    for code, mass in items:
        if mass <= 0 or mass > capacity:
            raise ValueError("specimen cannot be loaded")
        if mass > remaining or len(current) >= slots:
            trays.append(current)
            current = []
            remaining = capacity
        remaining -= mass
        current.append(code)
    if current:
        trays.append(current)
    return trays
