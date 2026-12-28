
import unittest
import pandas as pd

from services.weakness import get_topic_weakness


class TestWeaknessDetection(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {
                "id": 1,
                "topic": "Arrays",
                "title": "Two Sum",
                "mistake": "Incorrect logic",
                "independent": 0,
                "solved": 0
            },
            {
                "id": 2,
                "topic": "Arrays",
                "title": "Maximum Subarray",
                "mistake": "None",
                "independent": 1,
                "solved": 1
            },
            {
                "id": 3,
                "topic": "Arrays",
                "title": "Best Time to Buy and Sell Stock",
                "mistake": "Missed edge case",
                "independent": 0,
                "solved": 1
            }
        ]

    def test_topic_is_detected(self):

        result = get_topic_weakness(self.attempts)

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["topic"], "Arrays")

    def test_attempt_count(self):

        result = get_topic_weakness(self.attempts)

        self.assertEqual(
            result.iloc[0]["total_attempts"],
            3
        )

    def test_known_outcomes(self):

        result = get_topic_weakness(self.attempts)

        self.assertEqual(
            result.iloc[0]["known_outcomes"],
            3
        )

    def test_weakness_score(self):

        result = get_topic_weakness(self.attempts)

        self.assertAlmostEqual(
            result.iloc[0]["weakness_score"],
            52.5,
            places=2
        )

    def test_insufficient_data(self):

        result = get_topic_weakness(self.attempts[:2])

        self.assertTrue(
            pd.isna(result.iloc[0]["weakness_score"])
        )

        self.assertEqual(
            result.iloc[0]["status"],
            "Not enough data"
        )

    def test_unknown_outcomes(self):

        attempts = [
            {
                "id": 1,
                "topic": "Graphs",
                "title": "BFS",
                "mistake": "Incorrect logic",
                "independent": 0,
                "solved": None
            },
            {
                "id": 2,
                "topic": "Graphs",
                "title": "DFS",
                "mistake": "Incorrect logic",
                "independent": 0,
                "solved": None
            },
            {
                "id": 3,
                "topic": "Graphs",
                "title": "Connected Components",
                "mistake": "None",
                "independent": 1,
                "solved": None
            }
        ]

        result = get_topic_weakness(attempts)

        self.assertTrue(
            pd.isna(result.iloc[0]["failure_rate"])
        )

        self.assertEqual(
            result.iloc[0]["known_outcomes"],
            0
        )

        self.assertAlmostEqual(
            result.iloc[0]["weakness_score"],
            66.67,
            places=2
        )


if __name__ == "__main__":
    unittest.main()
