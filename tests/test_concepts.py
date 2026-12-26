import unittest

from _memory._engine.concepts import discover


class ConceptDiscoveryTests(unittest.TestCase):
    def test_discovers_shared_two_context_relation_and_complete_evidence(self):
        records = [
            {"id": "1", "source_pattern": "event", "slots": {"animal": "frog", "action": "sitting"}},
            {"id": "2", "source_pattern": "event", "slots": {"animal": "frog", "action": "swimming"}},
            {"id": "3", "source_pattern": "event", "slots": {"animal": "duck", "action": "sitting"}},
            {"id": "4", "source_pattern": "event", "slots": {"animal": "duck", "action": "swimming"}},
            {"id": "5", "source_pattern": "event", "slots": {"animal": "cat", "action": "sitting"}},
            {"id": "6", "source_pattern": "event", "slots": {"animal": "owl"}},
            {"id": "7", "source_pattern": "event", "slots": {"action": "flying"}},
            {"id": "8", "source_pattern": "event", "slots": {"animal": "frog", "action": "flying"}},
        ]
        found = discover(records)
        relation = next(item for item in found if item["member_role"] == "animal"
                        and item["context_role"] == "action"
                        and item["contexts"] == ["sitting", "swimming"])
        self.assertEqual(relation["members"], ["duck", "frog"])
        self.assertEqual(relation["support"], 4)
        self.assertEqual([row["status"] for row in relation["evidence"]],
                         ["support", "support", "support", "support", "partial", "missing", "missing", "other"])
        self.assertRegex(relation["id"], r"^tk_learned_[0-9a-f]{16}$")
        self.assertEqual(discover(records), found)

    def test_duplicate_ids_do_not_inflate_support_but_conflicts_fail(self):
        records = [
            {"id": "a", "source_pattern": "p", "slots": {"m": "one", "c": "x"}},
            {"id": "a", "source_pattern": "p", "slots": {"m": "one", "c": "x"}},
            {"id": "b", "source_pattern": "p", "slots": {"m": "one", "c": "y"}},
            {"id": "c", "source_pattern": "p", "slots": {"m": "two", "c": "x"}},
            {"id": "d", "source_pattern": "p", "slots": {"m": "two", "c": "y"}},
        ]
        relation = next(item for item in discover(records) if item["member_role"] == "m"
                        and item["context_role"] == "c" and item["contexts"] == ["x", "y"])
        self.assertEqual((relation["members"], relation["support"]), (["one", "two"], 4))
        records.append({"id": "a", "source_pattern": "p", "slots": {"m": "different", "c": "x"}})
        with self.assertRaises(ValueError):
            discover(records)

    def test_validation_and_min_members(self):
        sample = [
            {"id": "1", "source_pattern": "p", "slots": {"m": "a", "c": "x"}},
            {"id": "2", "source_pattern": "p", "slots": {"m": "a", "c": "y"}},
            {"id": "3", "source_pattern": "p", "slots": {"m": "b", "c": "x"}},
            {"id": "4", "source_pattern": "p", "slots": {"m": "b", "c": "y"}},
        ]
        self.assertEqual(discover(sample, 3), [])
        for bad in (True, 1, 0, 2.5):
            with self.assertRaises(ValueError):
                discover([], bad)
        with self.assertRaises(ValueError):
            discover([{"id": "1", "source_pattern": "p", "slots": {"m": ""}}])


if __name__ == "__main__":
    unittest.main()
