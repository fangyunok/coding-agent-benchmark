from collections import Counter


class LoanDesk:
    def __init__(self, copies):
        self._copies = dict(copies)
        self._orders = {}

    def available(self, code):
        return self._copies.get(code, 0)

    def reserve(self, ticket, picks):
        if not picks or ticket in self._orders:
            return False
        order = Counter(picks)
        if any(self.available(code) < qty for code, qty in order.items()):
            return False
        for code, qty in order.items():
            self._copies[code] -= qty
        self._orders[ticket] = order
        return True

    def release(self, ticket):
        order = self._orders.pop(ticket, None)
        if order is None:
            return False
        for code, qty in order.items():
            self._copies[code] += qty
        return True
