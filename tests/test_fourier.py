import unittest

import numpy as np

from _memory._engine.fourier import Field, interference_score, phase


class FourierFieldTests(unittest.TestCase):
    def test_phase_is_deterministic_and_unit_modulus(self):
        a = phase("cue:pond", 128)
        b = phase("cue:pond", 128)
        np.testing.assert_array_equal(a, b)
        np.testing.assert_allclose(np.abs(a), 1.0)
        self.assertFalse(np.allclose(a, phase("cue:forest", 128)))

    def test_add_and_search_retrieve_deterministically(self):
        field = Field(2048)
        field.add("frog-at-pond", {"subject:frog": 1, "location:pond": 1})
        field.add("duck-at-pond", {"subject:duck": 1, "location:pond": 1})
        field.add("frog-in-forest", {"subject:frog": 1, "location:forest": 1})

        self.assertEqual(field.search({"subject:frog": 1, "location:pond": 1})[0][0], "frog-at-pond")
        # Partial cues retrieve both memories containing that cue, with a strong
        # exact match over random cross interference.
        pond = field.search({"location:pond": 1})
        self.assertEqual({item[0] for item in pond[:2]}, {"frog-at-pond", "duck-at-pond"})
        self.assertEqual(field.search({"location:pond": 1}), field.search({"location:pond": 1}))

    def test_damaged_bins_still_retrieve(self):
        field = Field(4096)
        field.add("alpha", {"kind:a": 1, "place:x": 0.5})
        field.add("beta", {"kind:b": 1, "place:y": 1})
        field.add("gamma", {"kind:c": 1, "place:z": 1})
        query = {"kind:a": 1, "place:x": 1}
        self.assertEqual(field.search(query, bins=512)[0][0], "alpha")
        self.assertEqual(field.search(query, bins=4096)[0][0], "alpha")

    def test_ifft_interference_equals_fourier_correlation(self):
        d = 512
        left = phase("bound cue", d) * phase("event:item", d)
        reference = phase("event:item", d)
        fourier_correlation = float((left @ reference.conj()).real / d)
        self.assertAlmostEqual(interference_score(left, reference), fourier_correlation, places=12)

    def test_persistence_constructor_and_validation(self):
        original = Field(16)
        original.add("one", {"x": 1})
        restored = Field(16, wave=original.wave, ids=original.ids)
        self.assertEqual(restored.ids, ["one"])
        np.testing.assert_array_equal(restored.wave, original.wave)
        with self.assertRaises(ValueError):
            original.add("one", {"x": 1})
        with self.assertRaises(ValueError):
            original.search({"x": 1}, bins=17)


if __name__ == "__main__":
    unittest.main()
