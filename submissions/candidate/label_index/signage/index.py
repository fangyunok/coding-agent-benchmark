from .normalize import key


class LabelIndex:
    def __init__(self):
        self._by_name = {}

    def rebuild(self, records):
        buckets = {}
        for code, (name, aliases) in records.items():
            for text in [name, *aliases]:
                normalized = key(text)
                if normalized:
                    buckets.setdefault(normalized, set()).add(code)
        self._by_name.update(buckets)

    def lookup(self, query):
        return sorted(self._by_name.get(key(query), ()))
