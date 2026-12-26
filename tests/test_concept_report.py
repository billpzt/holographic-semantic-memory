"""Concept mining reports retain instance provenance and save private snapshots."""

from pathlib import Path
import shutil
import tempfile
import unittest

from _memory._tools.concept_report import report, save_proposal
from _memory._tools.instances import save_instance
from _memory._tools.reconstruct import _frontmatter


class ConceptReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        base = Path(__file__).resolve().parents[1]
        shutil.copytree(base / "_memory/_system", self.root / "_memory/_system")
        self.rows = [
            ("sitting", "pond"), ("sitting", "lake"),
            ("swimming", "pond"), ("swimming", "lake"),
        ]
        for index, (action, location) in enumerate(self.rows):
            save_instance(
                f"mem_frog_{index}", "pt_event_01",
                {"subject": "tk_frog", "action": f"tk_{action}", "location": f"tk_{location}"},
                self.root,
                {"source": f"field note {index}", "timestamp": f"2026-01-0{index + 1}T12:00:00Z"},
            )

    def tearDown(self):
        self.temp.cleanup()

    def test_report_has_sorted_members_and_complete_evidence(self):
        candidates = report(self.root)
        action_candidate = next(
            item for item in candidates
            if item["member_role"] == "action" and item["context_role"] == "location"
            and item["contexts"] == ["tk_lake", "tk_pond"]
        )
        self.assertEqual(action_candidate["members"], ["tk_sitting", "tk_swimming"])
        self.assertEqual(action_candidate["support"], 4)
        self.assertEqual(action_candidate["kind"], "proposed_concept")
        self.assertTrue(action_candidate["label"])
        self.assertEqual(len(action_candidate["id"]), len("tk_learned_") + 16)
        self.assertEqual(action_candidate["evidence"][0]["status"], "support")
        self.assertEqual(action_candidate["evidence"][0]["source"], "field note 0")
        self.assertEqual(action_candidate["evidence"][0]["slots"]["subject"], "tk_frog")
        self.assertIn("FROG", action_candidate["evidence"][0]["text"])

    def test_filter_matches_id_member_or_context(self):
        all_items = report(self.root)
        selected = next(item for item in all_items if item["member_role"] == "action")
        for value in (selected["id"], "tk_sitting", "tk_pond"):
            self.assertIn(selected["id"], {item["id"] for item in report(self.root, token=value)})
        self.assertEqual(report(self.root, token="tk_volcano"), [])

    def test_save_proposal_is_private_and_exclusive(self):
        selected = next(item for item in report(self.root) if item["member_role"] == "action")
        path = save_proposal(selected["id"], self.root)
        self.assertEqual(path.parent, self.root / "_memory/_agent/proposals")
        data = _frontmatter(path)
        self.assertEqual(data["id"], selected["id"])
        self.assertEqual(data["proposal"]["evidence"], selected["evidence"])
        self.assertIn("Review the evidence", path.read_text(encoding="utf-8"))
        before = path.read_bytes()
        with self.assertRaises(FileExistsError):
            save_proposal(selected["id"], self.root)
        self.assertEqual(path.read_bytes(), before)

    def test_recall_uses_current_members_and_ignores_stale_snapshot(self):
        from _memory._engine.index import recall
        concept = next(c for c in report(self.root) if c["member_role"] == "action")
        snapshot = save_proposal(concept["id"], self.root)
        opts = dict(root_dir=self.root, dimensions=128, bins=41, as_of="2026-01-10")
        scores = recall(concept=concept["id"], **opts)
        parts = [dict((r["id"], r["score"]) for r in recall({"action": token}, **opts))
                 for token in concept["members"]]
        for row in scores:
            self.assertAlmostEqual(row["score"], sum(p[row["id"]] for p in parts) / len(parts))
        (self.root / "_memory/_agent/instances/mem_frog_0.md").unlink()
        self.assertTrue(snapshot.is_file())
        with self.assertRaisesRegex(ValueError, "unsupported concept"):
            recall(concept=concept["id"], **opts)

    def test_rejects_unmatched_or_unsafe_ids(self):
        with self.assertRaises(ValueError):
            save_proposal("../../bad", self.root)
        with self.assertRaises(ValueError):
            save_proposal("tk_learned_0000000000000000", self.root)


if __name__ == "__main__":
    unittest.main()
