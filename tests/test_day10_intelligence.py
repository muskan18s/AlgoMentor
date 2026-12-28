
import unittest

from services.progress_trends import (
    prepare_trend_data,
    get_weekly_performance_trends,
    get_performance_period_comparison,
    get_progress_trends
)

from services.topic_mastery import (
    calculate_topic_mastery,
    get_topic_mastery_summary,
    get_mastery_status
)

from services.practice_recommendations import (
    get_practice_recommendations,
    get_learning_insights
)


class TestDay10Intelligence(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {
                "id": 1,
                "topic": "Arrays",
                "attempted_at": "2025-01-01 10:00:00",
                "time_taken": 30,
                "independent": 1,
                "solved": 1,
                "mistake": "None"
            },
            {
                "id": 2,
                "topic": "Arrays",
                "attempted_at": "2025-01-02 10:00:00",
                "time_taken": 25,
                "independent": 1,
                "solved": 1,
                "mistake": "None"
            },
            {
                "id": 3,
                "topic": "Arrays",
                "attempted_at": "2025-01-03 10:00:00",
                "time_taken": 20,
                "independent": 1,
                "solved": 1,
                "mistake": "None"
            },
            {
                "id": 4,
                "topic": "DP",
                "attempted_at": "2025-01-04 10:00:00",
                "time_taken": 60,
                "independent": 0,
                "solved": 0,
                "mistake": "Incorrect logic"
            },
            {
                "id": 5,
                "topic": "DP",
                "attempted_at": "2025-01-05 10:00:00",
                "time_taken": 55,
                "independent": 0,
                "solved": 0,
                "mistake": "Incorrect logic"
            },
            {
                "id": 6,
                "topic": "DP",
                "attempted_at": "2025-01-06 10:00:00",
                "time_taken": 50,
                "independent": 0,
                "solved": 0,
                "mistake": "Missed edge case"
            }
        ]

    # ------------------------------------------
    # PROGRESS TRENDS
    # ------------------------------------------

    def test_prepare_trend_data(self):

        df = prepare_trend_data(self.attempts)

        self.assertEqual(len(df), 6)
        self.assertIn("mistake_flag", df.columns)

    def test_weekly_performance_trends(self):

        weekly = get_weekly_performance_trends(
            self.attempts
        )

        self.assertEqual(len(weekly), 2)

        self.assertEqual(
            int(weekly.iloc[0]["total_attempts"]), 5
        )

    def test_empty_weekly_trends(self):

        result = get_weekly_performance_trends([])

        self.assertTrue(result.empty)

    def test_period_comparison_empty_data(self):

        result = get_performance_period_comparison([])

        self.assertFalse(result["available"])

    def test_period_comparison(self):

        attempts = []

        for index in range(14):

            attempts.append({
                "id": index + 1,
                "attempted_at": (
                    f"2025-01-{index + 1:02d} 10:00:00"
                ),
                "time_taken": 40,
                "independent": 0,
                "solved": 0,
                "mistake": "Incorrect logic"
            })

        for index in range(14):

            day = index + 15

            attempts.append({
                "id": index + 15,
                "attempted_at": (
                    f"2025-01-{day:02d} 10:00:00"
                ),
                "time_taken": 20,
                "independent": 1,
                "solved": 1,
                "mistake": "None"
            })

        result = get_performance_period_comparison(
            attempts
        )

        self.assertTrue(result["available"])

        self.assertEqual(
            result["current"]["attempts"], 14
        )

        self.assertEqual(
            result["previous"]["attempts"], 14
        )

        self.assertEqual(
            result["changes"]["independent_rate"], 100
        )

        self.assertEqual(
            result["changes"]["success_rate"], 100
        )

        self.assertEqual(
            result["changes"]["average_time"], -20
        )

        self.assertEqual(
            result["changes"]["mistake_rate"], -100
        )

    def test_combined_trends(self):

        result = get_progress_trends(self.attempts)

        self.assertIn("weekly", result)
        self.assertIn("comparison", result)

    # ------------------------------------------
    # TOPIC MASTERY
    # ------------------------------------------

    def test_mastery_status(self):

        self.assertEqual(
            get_mastery_status(None, 2),
            "Not Enough Data"
        )

        self.assertEqual(
            get_mastery_status(90, 3),
            "Mastered"
        )

        self.assertEqual(
            get_mastery_status(70, 3),
            "Developing"
        )

        self.assertEqual(
            get_mastery_status(30, 3),
            "Needs Practice"
        )

    def test_topic_mastery(self):

        result = calculate_topic_mastery(
            self.attempts
        )

        self.assertEqual(len(result), 2)

        arrays = result[
            result["topic"] == "Arrays"
        ].iloc[0]

        dp = result[
            result["topic"] == "DP"
        ].iloc[0]

        self.assertEqual(
            arrays["mastery_score"], 100
        )

        self.assertEqual(
            arrays["status"], "Mastered"
        )

        self.assertEqual(
            dp["mastery_score"], 0
        )

        self.assertEqual(
            dp["status"], "Needs Practice"
        )

    def test_insufficient_attempts(self):

        attempts = [
            {
                "topic": "Trees",
                "independent": 1,
                "solved": 1,
                "mistake": "None"
            }
        ]

        result = calculate_topic_mastery(attempts)

        self.assertIsNone(
            result.iloc[0]["mastery_score"]
        )

        self.assertEqual(
            result.iloc[0]["status"],
            "Not Enough Data"
        )

    def test_unknown_outcomes(self):

        attempts = [
            {
                "topic": "Graphs",
                "independent": 1,
                "solved": None,
                "mistake": "None"
            },
            {
                "topic": "Graphs",
                "independent": 1,
                "solved": None,
                "mistake": "None"
            },
            {
                "topic": "Graphs",
                "independent": 0,
                "solved": None,
                "mistake": "Incorrect logic"
            }
        ]

        result = calculate_topic_mastery(attempts)

        self.assertEqual(
            result.iloc[0]["mastery_score"], 66.67
        )

        self.assertEqual(
            result.iloc[0]["known_outcomes"], 0
        )

    def test_mastery_summary(self):

        result = get_topic_mastery_summary(
            self.attempts
        )

        self.assertEqual(result["total_topics"], 2)
        self.assertEqual(result["mastered_topics"], 1)
        self.assertEqual(result["needs_practice"], 1)
        self.assertEqual(result["average_mastery"], 50)

    def test_empty_mastery(self):

        result = get_topic_mastery_summary([])

        self.assertEqual(result["total_topics"], 0)
        self.assertIsNone(result["average_mastery"])

    # ------------------------------------------
    # RECOMMENDATIONS
    # ------------------------------------------

    def test_practice_recommendations(self):

        result = get_practice_recommendations(
            self.attempts
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(
            result[0]["topic"], "DP"
        )

        self.assertEqual(
            result[0]["priority"], "High"
        )

        self.assertEqual(
            result[1]["priority"], "Maintain"
        )

    def test_learning_insights(self):

        result = get_learning_insights(
            self.attempts
        )

        self.assertEqual(
            result["weakest_topic"]["topic"], "DP"
        )

        self.assertEqual(
            result["strongest_topic"]["topic"], "Arrays"
        )

        self.assertEqual(
            result["total_recommendations"], 2
        )

    def test_empty_recommendations(self):

        self.assertEqual(
            get_practice_recommendations([]), []
        )

        result = get_learning_insights([])

        self.assertIsNone(result["weakest_topic"])
        self.assertIsNone(result["strongest_topic"])
        self.assertEqual(
            result["total_recommendations"], 0
        )


if __name__ == "__main__":
    unittest.main()
