import tempfile
import unittest
from pathlib import Path

from _memory._tools.reconstruct import load_token, reconstruct_memory, validate_catalog

ROOT = Path(__file__).resolve().parents[1]


class SymbolicCatalogTests(unittest.TestCase):
    def test_catalog_and_frog_demo(self):
        validate_catalog(ROOT)
        text, values = reconstruct_memory("pt_event_01", {
            "subject": "tk_frog", "descriptor_1": "tk_green",
            "action": "tk_sitting", "location": "tk_pond",
        }, ROOT)
        self.assertEqual(text, "The GREEN FROG was SITTING in the POND.")
        self.assertEqual(values["subject"], "FROG")

    def test_optional_descriptor_can_be_omitted(self):
        text, _ = reconstruct_memory("pt_event_01", {
            "subject": "tk_frog", "action": "tk_sitting", "location": "tk_pond",
        }, ROOT)
        self.assertEqual(text, "The FROG was SITTING in the POND.")

    def test_frog_uses_typed_hierarchy_and_weighted_associations(self):
        frog = load_token("tk_frog", ROOT)
        self.assertEqual(frog["is_a"], ["tk_amphibian"])
        self.assertEqual(frog["decomposes_to"], [])
        self.assertEqual(frog["associated_with"], [
            {"token": "tk_water", "weight": 0.8}, {"token": "tk_green", "weight": 0.5},
        ])

    def test_agent_token_precedes_system_token(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            agent = root / "_memory" / "_agent" / "tokens"
            agent.mkdir(parents=True)
            (agent / "tk_green.md").write_text(
                "---\nid: tk_green\ntype: semantic_token\nis_base: true\n"
                "decomposes_to: []\nis_a: []\nassociated_with: []\naliases: [custom]\n---\n", encoding="utf-8")
            self.assertEqual(load_token("tk_green", root)["aliases"], ["custom"])

    def test_decomposition_and_type_cycles_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "_memory" / "_system" / "tokens"
            folder.mkdir(parents=True)
            for token_id, decomp, is_a in (("tk_a", "[tk_b]", "[]"), ("tk_b", "[tk_a]", "[]")):
                (folder / f"{token_id}.md").write_text(
                    f"---\nid: {token_id}\ntype: semantic_token\nis_base: false\n"
                    f"decomposes_to: {decomp}\nis_a: {is_a}\nassociated_with: []\n---\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "decomposes_to cycle"):
                validate_catalog(root)
            for path in folder.glob("*.md"):
                text = path.read_text(encoding="utf-8").replace("is_base: false", "is_base: true")
                text = text.replace("decomposes_to: [tk_a]", "decomposes_to: []")
                text = text.replace("decomposes_to: [tk_b]", "decomposes_to: []").replace("is_a: []", "is_a: [tk_b]" if path.stem == "tk_a" else "is_a: [tk_a]")
                path.write_text(text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "is_a cycle"):
                validate_catalog(root)


if __name__ == "__main__":
    unittest.main()
