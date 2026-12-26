from collections import defaultdict

from .normalize import key


class LabelIndex:
    def __init__(self):
        self._by_name = {}

    def rebuild(self, records):
        snapshot = defaultdict(list)
        for code in sorted(records):
            name, aliases = records[code]
            for term in {key(text) for text in [name, *aliases]}:
                if term:
                    snapshot[term].append(code)
        self._by_name = dict(snapshot)

    def lookup(self, query):
        return list(self._by_name.get(key(query), ()))
