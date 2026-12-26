import unittest

from museum_bench.checks import equal


class NestedValues(unittest.TestCase):
    def test_false_is_not_a_count(self):
        with self.assertRaises(AssertionError):
            equal((False, []), (0, []))

    def test_inner_endpoints_must_be_integers(self):
        with self.assertRaises(AssertionError):
            equal([(1.0, 5)], [(1, 5)])

    def test_exact_structure(self):
        equal((1, [(1, 4)]), (1, [(1, 4)]))
        with self.assertRaises(AssertionError):
            equal((1, [[1, 4]]), (1, [(1, 4)]))
