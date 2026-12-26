"""Integration checks against a private copy of the shipped catalog."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from _memory._engine.index import recall
from _memory._tools.instances import save_instance


class RecallTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(Path(__file__).resolve().parents[1] / "_memory/_system",
                        self.root / "_memory/_system")
        self.cache = self.root / "_memory/_agent/fields/episodic.npz"
        self.slots = dict(subject="tk_frog", action="tk_sitting", location="tk_pond")

    def query(self, **kw):
        return recall(root_dir=self.root, **kw)

    def test_partial_exact_and_associative(self):
        save_instance("mem_plain", "pt_event_01", self.slots, self.root)
        self.assertEqual(self.query(token="tk_water", exact=True), [])
        self.assertFalse(self.cache.exists())
        row, = self.query(token="tk_water")
        self.assertGreater(row["score"], 0.45)
        self.assertEqual(row["text"], "The FROG was SITTING in the POND.")
        self.assertNotIn("descriptor_1", row["slots"])
        self.assertEqual(self.query(slots={"location": "tk_pond"}, exact=True)[0]["id"], "mem_plain")
        with self.assertRaises(ValueError):
            self.query(token="tk_missing")

    def test_cache_hit_change_damage_deletion(self):
        self.query(rebuild=True)
        save_instance("mem_a", "pt_event_01", self.slots, self.root)
        q = dict(slots={"subject": "tk_frog"})
        first = self.query(**q)
        self.assertEqual(first[0]["id"], "mem_a")
        with patch("_memory._engine.index.Field.add", side_effect=AssertionError):
            self.assertEqual(first, self.query(**q))
        self.cache.write_bytes(b"damaged")
        self.assertEqual(first, self.query(**q))
        save_instance("mem_b", "pt_event_01", dict(self.slots, descriptor_1="tk_green"), self.root)
        self.assertEqual(self.query(slots={"descriptor_1": "tk_green"}, bins=2048)[0]["id"], "mem_b")
        (self.root / "_memory/_agent/instances/mem_a.md").unlink()
        self.assertEqual([r["id"] for r in self.query(**q)], ["mem_b"])

    def test_reversed_causal_roles(self):
        a = dict(cause_entity="tk_fire", cause_action="tk_spreading",
                 effect_entity="tk_mountain", effect_action="tk_erupting")
        b = dict(cause_entity="tk_mountain", cause_action="tk_erupting",
                 effect_entity="tk_fire", effect_action="tk_spreading")
        for key, slots in (("mem_a", a), ("mem_b", b)):
            save_instance(key, "pt_causal_01", slots, self.root)
        for role, expected in (("cause_entity", "mem_a"), ("effect_entity", "mem_b")):
            rows = self.query(slots={role: "tk_fire"})
            self.assertEqual(rows[0]["id"], expected)
            self.assertGreater(rows[0]["score"] - rows[1]["score"], 0.5)

    def test_unobserved_descriptor_and_semantic_edit(self):
        save_instance("mem_test", "pt_event_01", self.slots, self.root)
        self.assertEqual(self.query(slots={"descriptor_1": "tk_green"}, exact=True), [])
        first = self.query(token="tk_green")[0]["score"]
        frog = self.root / "_memory/_system/tokens/tk_frog.md"
        frog.write_text(frog.read_text(encoding="utf8").replace("weight: 0.5", "weight: 0.1"),
                        encoding="utf8")
        self.assertGreater(first - self.query(token="tk_green")[0]["score"], 0.3)

    def test_strength_changes_cached_field_without_changing_exact_evidence(self):
        from _memory._engine.dynamics import reinforce
        record = save_instance("mem_a", "pt_event_01", self.slots, self.root,
                               {"timestamp": "2025-01-01T00:00:00Z"})
        query = {"token": "tk_frog", "as_of": "2025-01-31"}
        initial, = self.query(**query)
        self.assertEqual(initial["strength"], 0.5)
        reinforce("mem_a", self.root, "2025-01-31")
        boosted, = self.query(**query)
        self.assertAlmostEqual(boosted["score"], 2 * initial["score"])
        self.assertEqual(boosted["strength"], 1)
        exact, = self.query(exact=True, token="tk_frog")
        self.assertEqual(exact, dict(record, score=1))
        save_instance("mem_b", "pt_event_01", dict(self.slots, descriptor_1="tk_green"),
                      self.root, {"timestamp": "2025-01-31T12:00:00Z"})
        self.assertTrue(all(r["strength"] == 1.25 for r in self.query(**query)))
        self.assertTrue(all(r["strength"] == 1 for r in self.query(**query, consolidated=False)))
