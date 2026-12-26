from pathlib import Path
import unittest

from _memory._tools.reconstruct import reconstruct_memory, validate_catalog


class HabitatTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]

    def test_catalog_validates_and_habitats_fill_event_location(self):
        validate_catalog(self.root)
        expected = {
            "tk_pond": "The FROG was SITTING in the POND.",
            "tk_lake": "The FROG was SITTING in the LAKE.",
            "tk_forest": "The FROG was SITTING in the FOREST.",
        }
        for location, text in expected.items():
            with self.subTest(location=location):
                reconstructed, slots = reconstruct_memory(
                    "pt_event_01",
                    {"subject": "tk_frog", "action": "tk_sitting", "location": location},
                    self.root,
                )
                self.assertEqual(reconstructed, text)
                self.assertEqual(slots["location"], location[3:].replace("_", " ").upper())


if __name__ == "__main__":
    unittest.main()
