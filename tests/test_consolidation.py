import copy
import unittest

from _memory._engine.consolidation import consolidate, factors


class ConsolidationTests(unittest.TestCase):
    def test_mines_literal_pairs_and_merges_equal_support_sets(self):
        records = [
            {"id": "mem_b", "source_pattern": "event", "slots": {
                "subject": "tk_frog", "action": "tk_sitting", "location": "tk_pond"}},
            {"id": "mem_a", "source_pattern": "event", "slots": {
                "subject": "tk_frog", "action": "tk_sitting", "location": "tk_pond"}},
            {"id": "mem_c", "source_pattern": "event", "slots": {
                "subject": "tk_frog", "action": "tk_sitting", "location": "tk_woods"}},
        ]
        groups = consolidate(records)
        self.assertEqual(groups, [
            {"pattern": "event", "slots": {"action": "tk_sitting", "location": "tk_pond",
                                               "subject": "tk_frog"},
             "ids": ["mem_a", "mem_b"], "support": 2},
            {"pattern": "event", "slots": {"action": "tk_sitting", "subject": "tk_frog"},
             "ids": ["mem_a", "mem_b", "mem_c"], "support": 3},
        ])

    def test_distinct_ids_patterns_threshold_and_no_mutation(self):
        records = [
            {"id": "mem_a", "source_pattern": "one", "slots": {"x": "tk_x", "y": "tk_y"}},
            {"id": "mem_a", "source_pattern": "one", "slots": {"x": "tk_x", "y": "tk_y"}},
            {"id": "mem_b", "source_pattern": "two", "slots": {"x": "tk_x", "y": "tk_y"}},
        ]
        original = copy.deepcopy(records)
        self.assertEqual(consolidate(records), [])
        self.assertEqual(consolidate(records, min_support=1), [
            {"pattern": "one", "slots": {"x": "tk_x", "y": "tk_y"},
             "ids": ["mem_a"], "support": 1},
            {"pattern": "two", "slots": {"x": "tk_x", "y": "tk_y"},
             "ids": ["mem_b"], "support": 1},
        ])
        self.assertEqual(records, original)

    def test_factors_are_nonstacking(self):
        self.assertEqual(factors([
            {"ids": ["mem_b", "mem_a"]}, {"ids": ["mem_a", "mem_c"]},
        ]), {"mem_a": 1.25, "mem_b": 1.25, "mem_c": 1.25})

    def test_invalid_min_support(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                consolidate([], min_support=value)


if __name__ == "__main__":
    unittest.main()
