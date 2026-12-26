import json
import shutil
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from _memory._engine.dynamics import reinforce, state_for
from _memory._tools.instances import save_instance


class DynamicsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        source = Path(__file__).resolve().parents[1] / "_memory" / "_system"
        shutil.copytree(source, self.root / "_memory" / "_system")
        self.created = date(2026, 1, 1)
        self.record = save_instance(
            "mem_dynamic", "pt_identity_01", {"entity": "tk_frog", "primary_descriptor": "tk_green",
            "category": "tk_living_being"}, self.root,
            {"timestamp": self.created.isoformat() + "T00:00:00Z", "source": "test", "importance": 0.5},
        )

    def test_initial_decay_and_fields(self):
        state = state_for([self.record], self.root, self.created + timedelta(days=30))["mem_dynamic"]
        self.assertEqual(state["age"], 30)
        self.assertEqual(state["halfLife"], 30.0)
        self.assertAlmostEqual(state["strength"], 0.5)
        self.assertEqual(state["boosts"], 0)

    def test_reinforcements_are_additive_decay_and_persisted(self):
        reinforce("mem_dynamic", self.root, self.created + timedelta(days=10))
        state = state_for([self.record], self.root, self.created + timedelta(days=10))["mem_dynamic"]
        self.assertAlmostEqual(state["strength"], 2 ** (-10 / 30) + 0.5)
        self.assertEqual(state["boosts"], 1)
        self.assertEqual(len(list((self.root / "_memory/_agent/reinforcements").glob("*.json"))), 1)

    def test_boosts_are_capped_and_future_events_ignored(self):
        for _ in range(6):
            reinforce("mem_dynamic", self.root, self.created)
        state = state_for([self.record], self.root, self.created)["mem_dynamic"]
        self.assertEqual(state["boosts"], 6)
        self.assertAlmostEqual(state["strength"], 3.0)
        future = self.root / "_memory/_agent/reinforcements/future.json"
        future.parent.mkdir(parents=True, exist_ok=True)
        future.write_text(json.dumps({"memory_id": "mem_dynamic", "created_at": self.record["metadata"]["timestamp"],
            "timestamp": "2026-01-03T00:00:00Z"}), encoding="utf-8")
        self.assertEqual(state_for([self.record], self.root, self.created)["mem_dynamic"]["boosts"], 6)

    def test_rejects_unknown_before_creation_and_future(self):
        with self.assertRaises(ValueError):
            reinforce("mem_absent", self.root, self.created)
        with self.assertRaises(ValueError):
            reinforce("mem_dynamic", self.root, self.created - timedelta(days=1))
        with self.assertRaises(ValueError):
            reinforce("mem_dynamic", self.root, date.today() + timedelta(days=3))

    def test_future_creation_age_clamps_to_zero_and_bad_event_is_reported(self):
        future_record = dict(self.record, id="mem_future", metadata=dict(self.record["metadata"]))
        future_record["metadata"]["timestamp"] = "2026-01-02T00:00:00Z"
        self.assertEqual(state_for([future_record], self.root, self.created)["mem_future"]["age"], 0)
        directory = self.root / "_memory/_agent/reinforcements"
        directory.mkdir(parents=True, exist_ok=True)
        for content in ("{", "{}", '{"memory_id": []}'):
            (directory / "broken.json").write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "broken.json"):
                state_for([self.record], self.root, self.created)
        self.assertEqual(state_for([future_record], self.root.parent / "unused", "1900-01-01")["mem_future"]["strength"], 1.0)


if __name__ == "__main__":
    unittest.main()
