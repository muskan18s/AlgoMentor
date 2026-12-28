
import unittest

from services.analytics import (
    get_overall_statistics,
    get_topic_statistics,
    get_difficulty_statistics,
    get_mistake_statistics,
    get_independent_statistics
)


class TestAnalytics(unittest.TestCase):

    def setUp(self):

        self.problems = [
            {"id": 1, "title": "Two Sum"},
            {"id": 2, "title": "Maximum Subarray"},
            {"id": 3, "title": "Binary Search"}
        ]

        self.attempts = [
            {
                "id": 1,
                "title": "Two Sum",
                "topic": "Arrays",
                "difficulty": "Easy",
                "time_taken": 25,
                "independent": 0,
                "mistake": "Time complexity too high"
            },
            {
                "id": 2,
                "title": "Two Sum",
                "topic": "Arrays",
                "difficulty": "Easy",
                "time_taken": 12,
                "independent": 1,
                "mistake": "None"
            },
            {
                "id": 3,
                "title": "Maximum Subarray",
                "topic": "Arrays",
                "difficulty": "Medium",
                "time_taken": 30,
                "independent": 0,
                "mistake": "Couldn't identify approach"
            }
        ]

    def test_overall_statistics(self):

        result = get_overall_statistics(
            self.attempts,
            self.problems
        )

        self.assertEqual(result["total_problems"], 3)
        self.assertEqual(result["total_attempts"], 3)
        self.assertEqual(result["independent_attempts"], 1)

        self.assertAlmostEqual(
            result["independent_rate"],
            33.3333,
            places=2
        )

        self.assertAlmostEqual(
            result["average_time"],
            22.3333,
            places=2
        )

    def test_topic_statistics(self):

        result = get_topic_statistics(self.attempts)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result.iloc[0]["total_attempts"], 3
        )

    def test_difficulty_statistics(self):

        result = get_difficulty_statistics(self.attempts)

        self.assertEqual(len(result), 2)

    def test_mistake_statistics(self):

        result = get_mistake_statistics(self.attempts)

        self.assertEqual(len(result), 2)

    def test_independent_statistics(self):

        result = get_independent_statistics(self.attempts)

        self.assertEqual(result["count"].sum(), 3)


if __name__ == "__main__":
    unittest.main()
