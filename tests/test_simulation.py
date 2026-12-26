import json
import shutil
import subprocess
import unittest
from pathlib import Path


NODE = shutil.which("node")
SCRIPT = Path(__file__).resolve().parents[1] / "_memory" / "_viewer" / "dynamics.js"


@unittest.skipUnless(NODE, "Node.js is required for browser simulation tests")
class SimulationTests(unittest.TestCase):
    def simulate(self, data, active, day, boosts=(), consolidated=False):
        source = "const sim=require(process.argv[1]);const x=JSON.parse(require('fs').readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(sim(x.data,new Set(x.active),x.day,x.boosts,x.consolidated)));"
        payload = json.dumps({"data": data, "active": active, "day": day,
                              "boosts": boosts, "consolidated": consolidated})
        result = subprocess.run([NODE, "-e", source, str(SCRIPT)], input=payload,
                                text=True, capture_output=True, check=True)
        return json.loads(result.stdout)

    def test_decay_boosts_floor_and_active_filter(self):
        data = {"records": [
            {"id": "a", "pattern": "p", "slots": {},
             "life": {"strength": 2, "halfLife": 2, "age": 0}},
            {"id": "off", "pattern": "p", "slots": {},
             "life": {"strength": 1, "halfLife": 1, "age": 0}},
        ]}
        out = self.simulate(data, ["a"], 2, [{"id": "a", "day": 1}, {"id": "a", "day": 3}])
        # Decay to day 1, add 0.5, decay to day 2.
        self.assertAlmostEqual(out["weights"]["a"], (2 * 2 ** -0.5 + 0.5) * 2 ** -0.5)
        self.assertNotIn("off", out["weights"])

    def test_day_thirty_multiple_boosts_and_snapshot_strength(self):
        data = {"records": [{"id": "a", "pattern": "p", "slots": {},
                             "life": {"strength": 2, "halfLife": 10, "age": 99}}]}
        out = self.simulate(data, ["a"], 30,
                            [{"id": "a", "day": 5}, {"id": "a", "day": 10},
                             {"id": "a", "day": 31}, {"id": "missing", "day": 1}])
        expected = ((2 * 2 ** -0.5 + 0.5) * 2 ** -0.5 + 0.5) * 2 ** -2
        self.assertAlmostEqual(out["weights"]["a"], expected)

        tiny = {"records": [{"id": "x", "pattern": "p", "slots": {},
                             "life": {"strength": 1e-20, "halfLife": 1, "age": 1000}}]}
        self.assertEqual(self.simulate(tiny, ["x"], 0)["weights"]["x"], 1e-8)

    def test_mines_and_merges_literal_pairs_by_support_even_without_consolidation(self):
        def record(id, slots):
            return {"id": id, "pattern": "p", "slots": slots,
                    "life": {"strength": 1, "halfLife": 10, "age": 0}}
        data = {"records": [record("a", {"subject": "frog", "place": "pond"}),
                            record("b", {"subject": "frog", "place": "pond"}),
                            record("c", {"subject": "frog", "place": "pond"}),
                            record("d", {"subject": "bird", "place": "pond"})]}
        out = self.simulate(data, ["a", "b", "c", "d"], 0)
        self.assertEqual(out["groups"], [{"pattern": "p", "slots": {"place": "pond", "subject": "frog"},
                                           "ids": ["a", "b", "c"], "support": 3}])

    def test_consolidation_multiplies_supported_weights_once(self):
        def record(id):
            return {"id": id, "pattern": "p", "slots": {"x": "same", "y": "same-too"},
                    "life": {"strength": 1, "halfLife": 4, "age": 0}}
        data = {"records": [record("a"), record("b"), record("c")]}
        out = self.simulate(data, ["a", "b", "c"], 0, consolidated=True)
        self.assertEqual(out["weights"], {"a": 1.25, "b": 1.25, "c": 1.25})


if __name__ == "__main__":
    unittest.main()
