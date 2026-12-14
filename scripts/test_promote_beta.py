import unittest

from promote_beta import promote


def entry(sw, hw):
    return {"software": sw, "hardware": [hw]}


class PromoteBetaTest(unittest.TestCase):
    def test_moves_beta_to_top_of_stable(self):
        catalog = {
            "firmware": [entry("v3.0.1", "v2.2"), entry("v2.0.1", "v2.1")],
            "beta": [entry("v3.1.0", "v2.2"), entry("v3.0.2", "v2.2")],
        }
        promote(catalog, "v3.1.0")
        self.assertEqual(catalog["firmware"][0], entry("v3.1.0", "v2.2"))
        self.assertEqual(len(catalog["firmware"]), 3)
        self.assertNotIn("beta", catalog)  # v3.0.2 is older, so it is dropped too

    def test_keeps_newer_betas_and_other_hardware(self):
        catalog = {
            "firmware": [entry("v3.0.1", "v2.2")],
            "beta": [entry("v3.2.0", "v2.2"), entry("v3.1.0", "v2.2"), entry("v3.0.0", "v2.1")],
        }
        promote(catalog, "v3.1.0")
        self.assertEqual(catalog["beta"], [entry("v3.2.0", "v2.2"), entry("v3.0.0", "v2.1")])

    def test_refuses_unknown_or_not_newer(self):
        with self.assertRaises(ValueError):
            promote({"firmware": [], "beta": []}, "v3.1.0")
        with self.assertRaises(ValueError):
            promote(
                {"firmware": [entry("v3.1.0", "v2.2")], "beta": [entry("v3.1.0", "v2.2")]},
                "v3.1.0",
            )


if __name__ == "__main__":
    unittest.main()
