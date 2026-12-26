import unittest

from _memory._engine.abstraction import derive


class AbstractionTests(unittest.TestCase):
    def test_ancestor_prediction_and_complete_evidence(self):
        graph = {
            "tk_frog": ["tk_amphibian"], "tk_salamander": ["tk_amphibian"],
            "tk_amphibian": ["tk_animal"], "tk_cat": ["tk_mammal"],
            "tk_mammal": ["tk_other"], "tk_other": [], "tk_animal": [], "tk_pond": [],
            "tk_entity": [],
        }
        read = lambda token: {"is_a": graph.get(token, [])}
        records = [
            {"id": "b", "source_pattern": "event", "slots": {"location": "tk_pond", "subject": "tk_salamander"}},
            {"id": "a", "source_pattern": "event", "slots": {"location": "tk_pond", "subject": "tk_frog"}},
            {"id": "c", "source_pattern": "event", "slots": {"location": "tk_pond", "subject": "tk_cat"}},
            {"id": "d", "source_pattern": "event", "slots": {"location": "tk_pond"}},
            {"id": "a", "source_pattern": "event", "slots": {"location": "tk_pond", "subject": "tk_frog"}},
        ]
        groups = derive(records, read)
        animal = next(g for g in groups if g["context_role"] == "location" and g["target_role"] == "subject" and g["category"] == "tk_animal")
        self.assertEqual((animal["support"], animal["observed"], animal["coverage"]), (2, 3, 2 / 3))
        self.assertEqual(animal["evidence"], [
            {"id": "a", "status": "support", "token": "tk_frog", "path": ["tk_frog", "tk_amphibian", "tk_animal"]},
            {"id": "b", "status": "support", "token": "tk_salamander", "path": ["tk_salamander", "tk_amphibian", "tk_animal"]},
            {"id": "c", "status": "other", "token": "tk_cat", "path": []},
            {"id": "d", "status": "missing", "token": None, "path": []},
        ])
        self.assertFalse(any(g["category"] == "tk_entity" for g in groups))

    def test_requires_two_strict_target_tokens_and_is_cycle_safe(self):
        graph = {"tk_a": ["tk_mid"], "tk_b": ["tk_mid"], "tk_mid": ["tk_top"], "tk_top": ["tk_mid"]}
        read = lambda token: {"is_a": graph.get(token, [])}
        records = [
            {"id": "1", "source_pattern": "p", "slots": {"x": "literal", "y": "tk_a"}},
            {"id": "2", "source_pattern": "p", "slots": {"x": "literal", "y": "tk_b"}},
        ]
        self.assertEqual([g["category"] for g in derive(records, read)], ["tk_mid", "tk_top"])
        records[1]["slots"]["y"] = "tk_a"
        self.assertEqual(derive(records, read), [])

    def test_different_role_only_and_validation(self):
        graph = {"one": ["class"], "two": ["class"], "class": []}
        records = [
            {"id": "1", "source_pattern": "p", "slots": {"x": "one"}},
            {"id": "2", "source_pattern": "p", "slots": {"x": "two"}},
        ]
        self.assertEqual(derive(records, lambda t: {"is_a": graph.get(t, [])}), [])
        for bad in (0, True, 1.5):
            with self.assertRaises(ValueError):
                derive([], lambda _: {}, bad)


if __name__ == "__main__":
    unittest.main()
