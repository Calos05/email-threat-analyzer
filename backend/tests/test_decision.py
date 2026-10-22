
import unittest

from backend.services.decision import build_decision


class TestDecision(unittest.TestCase):

    def test_all_combinations(self):
        cases = [
            (1, 1, "possible_threat"),
            (1, 0, "possible_threat"),
            (0, 1, "spam"),
            (0, 0, "safe")
        ]

        for phishing, spam, expected in cases:
            with self.subTest(phishing=phishing, spam=spam):
                results = {
                    "phishing": {"prediction": phishing},
                    "spam": {"prediction": spam}
                }

                decision = build_decision(results)

                self.assertEqual(
                    decision["category"],
                    expected
                )


if __name__ == "__main__":
    unittest.main()
