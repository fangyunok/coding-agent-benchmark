from .normalize import key


class LabelIndex:
    def __init__(self):
        self._by_name = {}

    def rebuild(self, records):
        self._by_name = {}
        for code, (name, aliases) in records.items():
            for text in [name, *aliases]:
                if key(text):
                    self._by_name[key(text)] = code

    def lookup(self, query):
        code = self._by_name.get(key(query))
        return [] if code is None else [code]
