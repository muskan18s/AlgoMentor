import unittest

from services.learning_analytics import (
    prepare_activity_data,
    get_daily_activity,
    get_weekly_activity,
    get_longest_streak,
    get_current_recorded_streak,
    get_consistency_summary,
    get_learning_consistency
)


class TestLearningAnalytics(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {"attempted_at": "2025-01-01 10:00:00"},
            {"attempted_at": "2025-01-02 11:00:00"},
            {"attempted_at": "2025-01-02 15:00:00"},
            {"attempted_at": "2025-01-04 09:00:00"},
            {"attempted_at": "2025-01-05 12:00:00"}
        ]

    def test_prepare_activity_data(self):

        df = prepare_activity_data(self.attempts)

        self.assertEqual(len(df), 5)
        self.assertIn("activity_date", df.columns)

    def test_invalid_timestamps_are_removed(self):

        attempts = [
            {"attempted_at": "2025-01-01 10:00:00"},
            {"attempted_at": "invalid"},
            {"attempted_at": None}
        ]

        df = prepare_activity_data(attempts)

        self.assertEqual(len(df), 1)

    def test_daily_activity(self):

        daily = get_daily_activity(self.attempts)

        self.assertEqual(len(daily), 4)

        self.assertEqual(
            daily["attempts"].tolist(),
            [1, 2, 1, 1]
        )

    def test_weekly_activity(self):

        weekly = get_weekly_activity(self.attempts)

        self.assertEqual(len(weekly), 1)
        self.assertEqual(
            int(weekly.iloc[0]["attempts"]), 5
        )
        self.assertEqual(
            int(weekly.iloc[0]["active_days"]), 4
        )

    def test_longest_streak(self):

        daily = get_daily_activity(self.attempts)

        self.assertEqual(
            get_longest_streak(daily), 2
        )

    def test_latest_recorded_streak(self):

        daily = get_daily_activity(self.attempts)

        self.assertEqual(
            get_current_recorded_streak(daily), 2
        )

    def test_consistency_summary(self):

        summary = get_consistency_summary(
            self.attempts
        )

        self.assertEqual(summary["total_attempts"], 5)
        self.assertEqual(summary["active_days"], 4)

        self.assertEqual(
            summary["average_attempts_per_active_day"],
            1.25
        )

        self.assertEqual(
            summary["most_active_day"],
            "2025-01-02"
        )

        self.assertEqual(
            summary["most_active_day_attempts"], 2
        )

        self.assertEqual(summary["longest_streak"], 2)

        self.assertEqual(
            summary["latest_recorded_streak"], 2
        )

        self.assertEqual(
            summary["latest_activity_date"],
            "2025-01-05"
        )

    def test_empty_data(self):

        summary = get_consistency_summary([])

        self.assertEqual(summary["total_attempts"], 0)
        self.assertEqual(summary["active_days"], 0)
        self.assertEqual(summary["longest_streak"], 0)
        self.assertIsNone(summary["latest_activity_date"])

        self.assertTrue(
            get_daily_activity([]).empty
        )

        self.assertTrue(
            get_weekly_activity([]).empty
        )

    def test_combined_learning_consistency(self):

        result = get_learning_consistency(
            self.attempts
        )

        self.assertIn("summary", result)
        self.assertIn("daily_activity", result)
        self.assertIn("weekly_activity", result)

        self.assertEqual(
            result["summary"]["total_attempts"], 5
        )


if __name__ == "__main__":
    unittest.main()
