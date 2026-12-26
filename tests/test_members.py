import json
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ActiveConceptTests(unittest.TestCase):
    def run_js(self, candidates, active_ids, minimum=2):
        payload = json.dumps({"candidates": candidates, "activeIds": active_ids,
                              "minimum": minimum})
        script = (
            "const activeConcepts = require(" +
            json.dumps(str(ROOT / "_memory" / "_viewer" / "concepts.js")) +
            "); const input = JSON.parse(process.argv[1]); "
            "process.stdout.write(JSON.stringify(activeConcepts(input.candidates, "
            "new Set(input.activeIds), input.minimum)));"
        )
        result = subprocess.run([shutil.which("node") or "node", "-e", script, payload],
                                check=True, capture_output=True, text=True)
        return json.loads(result.stdout)

    @staticmethod
    def ev(identifier, member, context, status="support"):
        return {"id": identifier, "member": member, "context": context, "status": status}

    @staticmethod
    def candidate(identifier, evidence):
        return {"id": identifier, "pattern": "p", "member_role": "member",
                "context_role": "context", "contexts": ["c1", "c2"],
                "members": ["stale"], "support": 999, "evidence": evidence}

    def test_recomputes_qualified_members_support_statuses_and_sorting(self):
        candidate = self.candidate("concept", [
            self.ev("z", "m2", "c2", "other"), self.ev("b", "m1", "c1"),
            self.ev("d", "m2", "c1"), self.ev("a", "m1", "c2"),
            self.ev("e", "m3", "c1"), self.ev("f", "m3", "else"),
            self.ev("g", None, "c1"), self.ev("inactive", "m4", "c1"),
        ])
        original = json.loads(json.dumps(candidate))
        [row] = self.run_js([candidate], ["z", "b", "d", "a", "e", "f", "g"])
        self.assertEqual(candidate, original)
        self.assertEqual(row["members"], ["m1", "m2"])
        self.assertEqual(row["support"], 4)
        self.assertEqual([item["id"] for item in row["evidence"]], ["a", "b", "d", "e", "f", "g", "z"])
        self.assertEqual({item["id"]: item["status"] for item in row["evidence"]}, {
            "a": "support", "b": "support", "d": "support", "e": "partial",
            "f": "other", "g": "missing", "z": "support",
        })

    def test_deduplicates_ids_and_drops_underqualified_concepts(self):
        rows = [
            self.candidate("one-member", [self.ev("a", "x", "c1"), self.ev("b", "x", "c2")]),
            self.candidate("duplicate", [self.ev("a", "x", "c1"),
                self.ev("a", "y", "c2"), self.ev("b", "x", "c1"), self.ev("c", "x", "c2")]),
            self.candidate("valid", [self.ev("a", "x", "c1"), self.ev("b", "x", "c2"),
                self.ev("c", "y", "c1"), self.ev("d", "y", "c2")]),
        ]
        result = self.run_js(rows, ["a", "b", "c", "d"])
        self.assertEqual([row["id"] for row in result], ["valid"])
        self.assertEqual(result[0]["support"], 4)

    def test_requires_two_distinct_contexts(self):
        row = self.candidate("bad-pair", [self.ev("a", "x", "c1"), self.ev("b", "y", "c1")])
        row["contexts"] = ["c1", "c1"]
        self.assertEqual(self.run_js([row], ["a", "b"]), [])


if __name__ == "__main__":
    unittest.main()
