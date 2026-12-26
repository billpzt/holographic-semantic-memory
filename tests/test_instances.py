import tempfile
import unittest
from pathlib import Path

from _memory._tools.instances import load_instances, save_instance


PATTERN = "\n".join([
    "---", "id: pt_test_01", "type: identity_pattern", "slots:", "  - name: entity", "    requires_token: tk_frog",
    "  - name: descriptor_1", "    requires_token: tk_green", "    optional: true", "    prefix_space: true",
    'template: "The {descriptor_1}{entity}."',
    "---", "# Test pattern", "",
])


class InstancePersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        pattern_path = self.root / "_memory" / "_system" / "patterns" / "pt_test_01.md"
        pattern_path.parent.mkdir(parents=True)
        pattern_path.write_text(PATTERN, encoding="utf-8")
        tokens_path = self.root / "_memory" / "_system" / "tokens"
        tokens_path.mkdir(parents=True)
        for token_id in ("tk_frog", "tk_green"):
            (tokens_path / f"{token_id}.md").write_text(
                f"---\nid: {token_id}\ntype: semantic_token\nis_base: true\n---\n", encoding="utf-8"
            )

    def tearDown(self):
        self.temp.cleanup()

    def test_named_slots_round_trip_and_metadata(self):
        saved = save_instance("mem_example_1", "pt_test_01", {"entity": "tk_frog", "descriptor_1": "tk_green"}, self.root,
                              {"source": "test", "confidence": 0.8, "importance": 0.6})
        loaded = load_instances(self.root)
        self.assertEqual(loaded, [saved])
        self.assertEqual(loaded[0]["text"], "The GREEN FROG.")
        self.assertTrue(loaded[0]["metadata"]["timestamp"])

    def test_optional_slot_can_be_omitted(self):
        loaded = save_instance("mem_partial", "pt_test_01", {"entity": "tk_frog"}, self.root)
        self.assertEqual(loaded["text"], "The FROG.")
        self.assertEqual(load_instances(self.root), [loaded])

    def test_refuses_overwrite_and_unsafe_ids(self):
        slots = {"entity": "tk_frog", "descriptor_1": "tk_green"}
        save_instance("mem_safe", "pt_test_01", slots, self.root)
        with self.assertRaises(FileExistsError):
            save_instance("mem_safe", "pt_test_01", slots, self.root)
        for bad_id in ("../mem_x", "memory_x", "mem_../x"):
            with self.subTest(bad_id=bad_id), self.assertRaises(ValueError):
                save_instance(bad_id, "pt_test_01", slots, self.root)

    def test_rejects_unknown_slots(self):
        with self.assertRaisesRegex(ValueError, "Unknown slot names"):
            save_instance("mem_bad", "pt_test_01", {"tk_frog": "tk_frog"}, self.root)

    def test_legacy_flat_tokens_used_has_clear_migration_error(self):
        content = "\n".join(["---", "id: mem_legacy", "source_pattern: pt_test_01",
            "tokens_used: [tk_frog, tk_green]", "timestamp: 2026-01-01T00:00:00Z", "source: legacy",
            "confidence: 0.5", "importance: 0.5", "---", "# Reconstructed Memory", "old text", ""])
        path = self.root / "_memory" / "_agent" / "instances" / "mem_legacy.md"
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "replacing tokens_used with a slots mapping"):
            load_instances(self.root)

    def test_legacy_named_tokens_used_dict_loads_without_timestamp_change(self):
        content = "\n".join(["---", "id: mem_legacy", "source_pattern: pt_test_01", "tokens_used:",
            "  entity: tk_frog", "  descriptor_1: tk_green", "timestamp: 2026-01-01T00:00:00Z",
            "source: legacy", "confidence: 0.5", "importance: 0.5", "---", "# Reconstructed Memory", "old text", ""])
        path = self.root / "_memory" / "_agent" / "instances" / "mem_legacy.md"
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")
        result = load_instances(self.root)[0]
        self.assertEqual(result["metadata"]["timestamp"], "2026-01-01T00:00:00Z")
        self.assertEqual(result["text"], "The GREEN FROG.")


if __name__ == "__main__":
    unittest.main()
