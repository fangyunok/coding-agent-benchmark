class LoanDesk:
    def __init__(self, copies):
        self._copies = dict(copies)
        self._reserved = {}

    def available(self, code):
        return self._copies.get(code, 0)

    def reserve(self, ticket, picks):
        if ticket in self._reserved or not picks:
            return False
        remaining = self._copies.copy()
        for code in picks:
            if remaining.get(code, 0) == 0:
                return False
            remaining[code] -= 1
        self._copies = remaining
        self._reserved[ticket] = tuple(picks)
        return True

    def release(self, ticket):
        if ticket not in self._reserved:
            return False
        for code in self._reserved.pop(ticket):
            self._copies[code] += 1
        return True
