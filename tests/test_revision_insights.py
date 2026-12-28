
import unittest

from services.revision_insights import (
    prepare_revision_data,
    get_overall_revision_statistics,
    get_topic_revision_statistics,
    get_problem_revision_statistics,
    get_recurring_struggles,
    get_revision_recommendations,
    get_revision_insights
)


class TestRevisionInsights(unittest.TestCase):

    def setUp(self):

        self.tasks = [
            {
                "id": 1,
                "problem_id": 101,
                "title": "Two Sum",
                "topic": "Arrays",
                "difficulty": "Easy",
                "status": "completed",
                "result": "independent",
                "interval_days": 1,
                "completed_at": "2026-12-15 10:00:00"
            },
            {
                "id": 2,
                "problem_id": 101,
                "title": "Two Sum",
                "topic": "Arrays",
                "difficulty": "Easy",
                "status": "completed",
                "result": "independent",
                "interval_days": 3,
                "completed_at": "2026-12-18 10:00:00"
            },
            {
                "id": 3,
                "problem_id": 102,
                "title": "Longest Substring",
                "topic": "Sliding Window",
                "difficulty": "Medium",
                "status": "completed",
                "result": "assisted",
                "interval_days": 1,
                "completed_at": "2026-12-16 10:00:00"
            },
            {
                "id": 4,
                "problem_id": 102,
                "title": "Longest Substring",
                "topic": "Sliding Window",
                "difficulty": "Medium",
                "status": "completed",
                "result": "not_solved",
                "interval_days": 1,
                "completed_at": "2026-12-17 10:00:00"
            },
            {
                "id": 5,
                "problem_id": 103,
                "title": "Binary Search",
                "topic": "Binary Search",
                "difficulty": "Easy",
                "status": "pending",
                "result": None,
                "interval_days": 1,
                "completed_at": None
            }
        ]

    def test_prepare_revision_data(self):

        result = prepare_revision_data(self.tasks)

        self.assertEqual(len(result), 4)

    def test_overall_statistics(self):

        result = get_overall_revision_statistics(
            self.tasks
        )

        self.assertEqual(result["total_revisions"], 4)
        self.assertEqual(result["independent"], 2)
        self.assertEqual(result["assisted"], 1)
        self.assertEqual(result["not_solved"], 1)
        self.assertEqual(result["success_rate"], 75.0)
        self.assertEqual(result["independent_rate"], 50.0)
        self.assertEqual(result["unique_problems"], 2)

    def test_topic_statistics(self):

        result = get_topic_revision_statistics(
            self.tasks
        )

        self.assertEqual(len(result), 2)

        sliding = result[
            result["topic"] == "Sliding Window"
        ].iloc[0]

        self.assertEqual(sliding["total_revisions"], 2)
        self.assertEqual(sliding["success_rate"], 50.0)
        self.assertEqual(sliding["status"], "Needs attention")

    def test_problem_statistics(self):

        result = get_problem_revision_statistics(
            self.tasks
        )

        self.assertEqual(len(result), 2)

        longest = result[
            result["title"] == "Longest Substring"
        ].iloc[0]

        self.assertEqual(longest["assisted"], 1)
        self.assertEqual(longest["not_solved"], 1)
        self.assertEqual(
            longest["status"],
            "Recurring difficulty"
        )

    def test_recurring_struggles(self):

        result = get_recurring_struggles(
            self.tasks
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result.iloc[0]["title"],
            "Longest Substring"
        )

    def test_recommendations(self):

        result = get_revision_recommendations(
            self.tasks
        )

        self.assertTrue(len(result) >= 1)

        self.assertEqual(
            result[0]["priority"],
            "High"
        )

    def test_pending_revisions_are_not_counted(self):

        result = get_overall_revision_statistics(
            self.tasks
        )

        self.assertEqual(
            result["total_revisions"],
            4
        )

        self.assertNotIn(
            103,
            get_problem_revision_statistics(
                self.tasks
            )["problem_id"].tolist()
        )

    def test_combined_insights(self):

        result = get_revision_insights(
            self.tasks
        )

        self.assertIn("overall", result)
        self.assertIn("topics", result)
        self.assertIn("problems", result)
        self.assertIn("struggles", result)
        self.assertIn("recommendations", result)

    def test_empty_data(self):

        result = get_revision_insights([])

        self.assertEqual(
            result["overall"]["total_revisions"],
            0
        )

        self.assertTrue(result["topics"].empty)
        self.assertTrue(result["problems"].empty)
        self.assertTrue(result["struggles"].empty)
        self.assertEqual(result["recommendations"], [])


if __name__ == "__main__":
    unittest.main()
