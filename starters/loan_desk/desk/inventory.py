class LoanDesk:
    def __init__(self, copies):
        self._copies = dict(copies)

    def available(self, code):
        return self._copies.get(code, 0)
