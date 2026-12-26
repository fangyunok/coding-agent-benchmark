"""Public behavioral checks. Each function receives a freshly imported submission."""

from datetime import date, datetime, time
from typing import NamedTuple


class Task(NamedTuple):
    group: str
    module: str
    checks: dict


def _same_value(actual, expected):
    # In Python, True == 1 even inside a list or a tuple.
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(
            _same_value(a, b) for a, b in zip(actual, expected)
        )
    return actual == expected


def equal(actual, expected):
    if not _same_value(actual, expected):
        raise AssertionError(f"预期 {expected!r}，实际 {actual!r}")


def rejects(function, *args):
    try:
        function(*args)
    except ValueError:
        return
    raise AssertionError(f"参数 {args!r} 应抛出 ValueError")


# 1. Half-open loan intervals on an integer timeline.
def gaps_empty(m):
    equal(m.gaps(8, 20, []), [(8, 20)])
    equal(m.gaps(8, 20, [(1, 8), (20, 33)]), [(8, 20)])


def gaps_clipped(m):
    equal(m.gaps(8, 20, [(5, 11), (16, 22)]), [(11, 16)])
    equal(m.gaps(8, 20, [(1, 24)]), [])


def gaps_touching(m):
    equal(m.gaps(0, 9, [(1, 3), (3, 5), (4, 8)]), [(0, 1), (8, 9)])
    equal(m.gaps(1, 5, [(1, 3), (3, 5)]), [])


def gaps_unordered(m):
    loans = [(17, 19), (7, 12), (8, 9), (3, 4), (7, 12)]
    before = list(loans)
    equal(m.gaps(1, 20, loans), [(1, 3), (4, 7), (12, 17), (19, 20)])
    equal(loans, before)


def gaps_invalid(m):
    rejects(m.gaps, 4, 4, [])
    rejects(m.gaps, 7, 5, [])
    rejects(m.gaps, 0, 9, [(10, 10)])
    rejects(m.gaps, 0, 9, [(0, 9), (5, 1)])


# 2. Maximum concurrent visitors, with all maximal windows.
def peaks_empty(m):
    equal(m.peak_windows([]), (0, []))


def peaks_overlap(m):
    visits = [(4, 12, 4), (0, 8, 5), (3, 5, 2)]
    before = list(visits)
    equal(m.peak_windows(visits), (11, [(4, 5)]))
    equal(visits, before)


def peaks_ties(m):
    equal(m.peak_windows([(2, 6, 4), (8, 10, 4)]), (4, [(2, 6), (8, 10)]))
    equal(m.peak_windows([(1, 9, 1), (1, 2, 2), (6, 8, 2)]),
          (3, [(1, 2), (6, 8)]))


def peaks_plateaus(m):
    equal(m.peak_windows([(1, 4, 4), (4, 7, 3), (4, 7, 1)]), (4, [(1, 7)]))
    equal(m.peak_windows([(2, 5, 1), (5, 9, 1), (3, 7, 2)]), (3, [(3, 7)]))


def peaks_invalid(m):
    for visit in [(3, 3, 1), (7, 4, 3), (1, 3, 0), (0, 3, -2)]:
        rejects(m.peak_windows, [(0, 1, 2), visit])


# 3. Greedy, stable loading of specimen trays.
def trays_empty(m):
    equal(m.pack([], 5, 2), [])


def trays_ordered(m):
    items = [("A", 4), ("B", 3), ("C", 1), ("D", 1)]
    before = list(items)
    equal(m.pack(items, 5, 4), [["A"], ["B", "C", "D"]])
    equal(items, before)


def trays_limits(m):
    equal(m.pack([("a", 1), ("b", 1), ("c", 1)], 9, 2), [["a", "b"], ["c"]])
    equal(m.pack([("a", 2), ("b", 3), ("c", 5)], 5, 2), [["a", "b"], ["c"]])


def trays_duplicates(m):
    equal(m.pack([("oak", 2), ("oak", 2), ("oak", 3)], 4, 5),
          [["oak", "oak"], ["oak"]])


def trays_invalid(m):
    for args in [([], 0, 3), ([], 3, 0), ([("x", 0)], 5, 3),
                 ([("x", -1)], 3, 2), ([("a", 4), ("b", 7)], 6, 3)]:
        rejects(m.pack, *args)


# 4. Calendar improvements with opening-date overrides.
MONDAY = date(2031, 3, 3)
TUESDAY = date(2031, 3, 4)
DAY = (time(9), time(17))
NIGHT = (time(21), time(2))


def at(day, hour, minute=0):
    return datetime.combine(day, time(hour, minute))


def hours_weekly(m):
    weekly = {0: DAY}
    equal(m.is_open(at(MONDAY, 9), weekly), True)
    equal(m.is_open(at(MONDAY, 17), weekly), False)
    equal(m.is_open(at(TUESDAY, 10), weekly), False)


def hours_override(m):
    special = {MONDAY: (time(13), time(20)), TUESDAY: DAY}
    equal(m.is_open(at(MONDAY, 10), {0: DAY}, special), False)
    equal(m.is_open(at(MONDAY, 18), {0: DAY}, special), True)
    equal(m.is_open(at(TUESDAY, 10), {0: DAY}, special), True)


def hours_closed(m):
    equal(m.is_open(at(MONDAY, 10), {0: DAY}, {MONDAY: None}), False)
    equal(m.is_open(at(TUESDAY, 11), {1: DAY}, {MONDAY: None}), True)


def hours_rollover(m):
    equal(m.is_open(at(MONDAY, 22), {0: NIGHT}), True)
    equal(m.is_open(at(TUESDAY, 1, 59), {0: NIGHT}, {TUESDAY: None}), True)
    equal(m.is_open(at(TUESDAY, 2), {0: NIGHT}), False)
    equal(m.is_open(at(TUESDAY, 1), {0: NIGHT}, {MONDAY: None}), False)
    equal(m.is_open(at(TUESDAY, 1), {0: DAY}, {MONDAY: NIGHT}), True)


def hours_invalid(m):
    bad = (time(8), time(8))
    rejects(m.is_open, at(MONDAY, 8), {0: bad})
    rejects(m.is_open, at(TUESDAY, 10), {0: bad, 1: DAY})
    equal(m.is_open(at(MONDAY, 10), {0: bad}, {MONDAY: DAY}), True)


# 5. Label index must represent the latest complete snapshot.
def labels_legacy(m):
    index = m.LabelIndex()
    index.rebuild({"T5": ("Pond Reed", [])})
    equal(index.lookup("  POND REED  "), ["T5"])
    equal(index.lookup("reed"), [])


def labels_unicode(m):
    index = m.LabelIndex()
    index.rebuild({"A": ("Ｓtraße  Fossil", []), "B": ("Café", [])})
    equal(index.lookup(" STRASSE\t fossil "), ["A"])
    equal(index.lookup("Cafe\u0301"), ["B"])


def labels_aliases(m):
    index = m.LabelIndex()
    index.rebuild({"S": ("Slate", ["Shale", "灰板岩", "  "])})
    equal(index.lookup(" SHALE "), ["S"])
    equal(index.lookup("灰板岩"), ["S"])
    equal(index.lookup("\t"), [])


def labels_collisions(m):
    index = m.LabelIndex()
    index.rebuild({"Z": ("Elm", ["elm"]), "A": ("Tree", ["Elm", "ELM"])})
    found = index.lookup("elm")
    equal(found, ["A", "Z"])
    found.clear()
    equal(index.lookup("elm"), ["A", "Z"])


def labels_rebuild(m):
    index = m.LabelIndex()
    index.rebuild({"1": ("Birch", ["Old"])})
    index.rebuild({"2": ("Alder", [])})
    equal(index.lookup("Birch"), [])
    equal(index.lookup("Old"), [])
    equal(index.lookup("Alder"), ["2"])
    index.rebuild({})
    equal(index.lookup("alder"), [])


# 6. All-or-nothing reservations for a lending desk.
def desk_legacy(m):
    stock = {"X": 2}
    desk = m.LoanDesk(stock)
    stock["X"] = 9
    equal(desk.available("X"), 2)
    equal(desk.available("missing"), 0)


def desk_reserve(m):
    stock = {"X": 3, "Y": 1}
    desk = m.LoanDesk(stock)
    items = ["X", "Y", "X"]
    equal(desk.reserve("p", items), True)
    items.clear()
    equal(desk.available("X"), 1)
    equal(desk.available("Y"), 0)
    equal(stock, {"X": 3, "Y": 1})
    equal(desk.release("p"), True)
    equal(desk.available("X"), 3)


def desk_conflict(m):
    desk = m.LoanDesk({"X": 2, "Y": 1})
    equal(desk.reserve("p", ["X"]), True)
    equal(desk.reserve("p", ["Y"]), False)
    equal(desk.available("Y"), 1)
    equal(desk.reserve("q", ["X", "X"]), False)
    equal(desk.reserve("q", []), False)
    equal(desk.reserve("q", ["X"]), True)


def desk_release(m):
    desk = m.LoanDesk({"X": 2})
    equal(desk.release("unknown"), False)
    equal(desk.reserve("x", ["X"]), True)
    equal(desk.reserve("y", ["X"]), True)
    equal(desk.release("x"), True)
    equal(desk.release("x"), False)
    equal(desk.available("X"), 1)
    equal(desk.reserve("x", ["X"]), True)
    equal(desk.available("X"), 0)


def desk_atomicity(m):
    desk = m.LoanDesk({"X": 2, "Y": 1})
    equal(desk.reserve("p", ["X", "missing"]), False)
    equal(desk.available("X"), 2)
    equal(desk.release("p"), False)
    equal(desk.reserve("p", ["X", "Y", "Y"]), False)
    equal(desk.available("X"), 2)
    equal(desk.available("Y"), 1)
    equal(desk.reserve("p", ["X", "Y"]), True)


TASKS = {
    "loan_gaps": Task("greenfield", "solution", {
        "empty": gaps_empty, "clipped": gaps_clipped, "touching": gaps_touching,
        "unordered": gaps_unordered, "invalid": gaps_invalid,
    }),
    "visit_peaks": Task("greenfield", "solution", {
        "empty": peaks_empty, "overlap": peaks_overlap, "ties": peaks_ties,
        "plateaus": peaks_plateaus, "invalid": peaks_invalid,
    }),
    "tray_batches": Task("greenfield", "solution", {
        "empty": trays_empty, "ordered": trays_ordered, "limits": trays_limits,
        "duplicates": trays_duplicates, "invalid": trays_invalid,
    }),
    "gallery_hours": Task("repository", "gallery", {
        "weekly": hours_weekly, "override": hours_override, "closed": hours_closed,
        "rollover": hours_rollover, "invalid": hours_invalid,
    }),
    "label_index": Task("repository", "signage", {
        "legacy": labels_legacy, "unicode": labels_unicode, "aliases": labels_aliases,
        "collisions": labels_collisions, "rebuild": labels_rebuild,
    }),
    "loan_desk": Task("repository", "desk", {
        "legacy": desk_legacy, "reserve": desk_reserve, "conflict": desk_conflict,
        "release": desk_release, "atomicity": desk_atomicity,
    }),
}
