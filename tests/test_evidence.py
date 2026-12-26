import json
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class EvidenceTests(unittest.TestCase):
    def run_js(self, candidates, active_ids, min_support=2):
        payload = json.dumps({"candidates": candidates, "activeIds": active_ids,
                              "minSupport": min_support})
        script = (
            "const activeAbstractions = require(" +
            json.dumps(str(ROOT / "_memory" / "_viewer" / "abstraction.js")) +
            "); const input = JSON.parse(process.argv[1]); "
            "process.stdout.write(JSON.stringify(activeAbstractions(input.candidates, "
            "new Set(input.activeIds), input.minSupport)));"
        )
        result = subprocess.run([shutil.which("node") or "node", "-e", script, payload],
                                check=True, capture_output=True, text=True)
        return json.loads(result.stdout)

    @staticmethod
    def candidate(identifier="c", evidence=None, **overrides):
        row = {"id": identifier, "pattern": "p", "context_role": "ctx",
               "context_token": "x", "target_role": "target", "category": "cat",
               "support": 90, "observed": 90, "coverage": 1,
               "evidence": evidence or []}
        row.update(overrides)
        return row

    @staticmethod
    def ev(identifier, status="support", token="leaf", path=None):
        return {"id": identifier, "status": status, "token": token,
                "path": path if path is not None else ["target", token, "cat"]}

    def test_recomputes_from_active_evidence_without_mutating_input(self):
        candidate = self.candidate(evidence=[
            self.ev("a", token="one"), self.ev("b", token="two"),
            self.ev("c", "other"), self.ev("d", "missing"),
            self.ev("inactive", token="three"),
        ])
        original = json.loads(json.dumps(candidate))
        result = self.run_js([candidate], ["a", "b", "c", "d"])
        self.assertEqual(candidate, original)
        self.assertEqual((result[0]["support"], result[0]["observed"],
                          result[0]["coverage"]), (2, 3, 2 / 3))
        self.assertEqual([item["id"] for item in result[0]["evidence"]], ["a", "b", "c", "d"])

    def test_requires_two_distinct_tokens_below_category_and_deduplicates_ids(self):
        duplicate = self.ev("a", token="one")
        candidates = [
            self.candidate("same-token", evidence=[duplicate, self.ev("b", token="one")]),
            self.candidate("duplicate-id", evidence=[duplicate, dict(duplicate, token="two"),
                                                      self.ev("b", token="one")]),
            self.candidate("category-token", evidence=[self.ev("a", token="cat", path=["target", "cat"]),
                                                        self.ev("b", token="other")]),
            self.candidate("two-tokens", evidence=[self.ev("a", token="one"),
                                                    self.ev("b", token="two")]),
        ]
        self.assertEqual([row["id"] for row in self.run_js(candidates, ["a", "b"])], ["two-tokens"])

    def test_threshold_empty_observations_and_stable_sort(self):
        rows = [
            self.candidate("z", evidence=[self.ev("a", token="x"), self.ev("b", token="y")]),
            self.candidate("b", evidence=[self.ev("a", token="x"), self.ev("b", token="y"),
                                           self.ev("c", token="z")]),
            self.candidate("a", evidence=[self.ev("a", token="x"), self.ev("b", token="y"),
                                           self.ev("c", "other")]),
            self.candidate("empty", evidence=[]),
        ]
        result = self.run_js(rows, ["a", "b", "c"], min_support=2)
        self.assertEqual([row["id"] for row in result], ["b", "z", "a"])
        self.assertEqual(result[1]["coverage"], 1)
        self.assertNotIn("empty", [row["id"] for row in result])


if __name__ == "__main__":
    unittest.main()
