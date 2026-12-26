from .normalize import key


class LabelIndex:
    def __init__(self):
        self._by_name = {}

    def rebuild(self, records):
        self._by_name = {key(name): code for code, (name, _) in records.items()}

    def lookup(self, query):
        code = self._by_name.get(key(query))
        return [] if code is None else [code]
