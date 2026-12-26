import unittest

from _memory._engine.concepts import discover
from _memory._engine.evaluation import evaluate


def _candidate(ident, members, evidence, contexts=("x", "y")):
    return {"id": ident, "pattern": "p", "member_role": "m", "context_role": "c",
            "contexts": list(contexts), "members": list(members),
            "support": sum(row["status"] == "support" for row in evidence),
            "evidence": evidence}


class EvaluationTests(unittest.TestCase):
    def test_scores_discovered_evidence_and_holdout_recovery(self):
        records = [
            {"id": "a1", "source_pattern": "p", "slots": {"m": "a", "c": "x"}},
            {"id": "a2", "source_pattern": "p", "slots": {"m": "a", "c": "x"}},
            {"id": "a3", "source_pattern": "p", "slots": {"m": "a", "c": "y"}},
            {"id": "a4", "source_pattern": "p", "slots": {"m": "a", "c": "y"}},
            {"id": "b1", "source_pattern": "p", "slots": {"m": "b", "c": "x"}},
            {"id": "b2", "source_pattern": "p", "slots": {"m": "b", "c": "x"}},
            {"id": "b3", "source_pattern": "p", "slots": {"m": "b", "c": "y"}},
            {"id": "b4", "source_pattern": "p", "slots": {"m": "b", "c": "y"}},
            {"id": "c1", "source_pattern": "p", "slots": {"m": "c", "c": "x"}},
        ]
        candidate = next(c for c in discover(records)
                         if c["member_role"] == "m" and c["context_role"] == "c")
        row = evaluate([candidate])[candidate["id"]]
        self.assertEqual(row["population"], 3)
        self.assertAlmostEqual(row["novelty"], 1 / 3)
        self.assertEqual(row["recovered"], 8)
        self.assertEqual(row["predictive"], 1.0)
        self.assertEqual(row["tests"], 1)
        self.assertEqual(row["p"], 1.0)
        self.assertEqual(row["decision"], "monitor")
        self.assertEqual(row["reasons"], ["adjusted"])

    def test_redundancy_nearest_tie_and_review(self):
        evidence = [
            {"member": "a", "context": "x", "status": "support"},
            {"member": "a", "context": "y", "status": "support"},
            {"member": "b", "context": "x", "status": "support"},
            {"member": "b", "context": "y", "status": "support"},
            {"member": "c", "context": "x", "status": "partial"},
        ]
        items = [_candidate("z", ["a", "b"], evidence),
                 _candidate("b-peer", ["a", "b"], evidence),
                 _candidate("a-peer", ["a", "b"], evidence)]
        result = evaluate(items)["z"]
        self.assertEqual(result["redundancy"], 1.0)
        self.assertEqual(result["nearest"], "a-peer")
        self.assertEqual(result["decision"], "review")
        self.assertEqual(result["reasons"], ["redundancy", "adjusted", "predictive"])

    def test_rare_repeated_pair_meets_retention_criteria(self):
        pairs = [(member, context) for member in ("a", "b", "c")
                 for context in ("x", "y")] * 2
        pairs.extend((str(i), "z") for i in range(9))
        rows = [{"id": str(i), "source_pattern": "p", "slots": {"m": m, "c": c}}
                for i, (m, c) in enumerate(pairs)]
        proposals = discover(rows)
        target = next(item for item in proposals if item["member_role"] == "m")
        score = evaluate(proposals)[target["id"]]
        self.assertAlmostEqual(score["adjusted"], 3 / 220)
        self.assertEqual(score["decision"], "retain")
        self.assertEqual(score["reasons"], [])

    def test_empty_input(self):
        self.assertEqual(evaluate([]), {})


if __name__ == "__main__":
    unittest.main()
