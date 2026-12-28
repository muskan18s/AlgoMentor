
import unittest

from services.mistake_patterns import (
    classify_mistake,
    prepare_mistake_data,
    get_pattern_statistics,
    get_topic_pattern_statistics,
    get_mistake_pattern_summary
)

from services.weakness_patterns import (
    get_recurring_patterns,
    get_pattern_topic_details,
    get_recurring_weakness_summary
)

from services.pattern_trends import (
    get_weekly_pattern_trends,
    compare_pattern_periods,
    get_pattern_trend_insights
)

from services.mistake_recommendations import (
    get_mistake_recommendations,
    get_mistake_learning_insights
)


class TestMistakeIntelligence(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {
                "id": 1,
                "topic": "Arrays",
                "mistake": "Missed edge case",
                "attempted_at": "2025-01-01 10:00:00"
            },
            {
                "id": 2,
                "topic": "Arrays",
                "mistake": "Missed edge case",
                "attempted_at": "2025-01-02 10:00:00"
            },
            {
                "id": 3,
                "topic": "Binary Search",
                "mistake": "Missed edge case",
                "attempted_at": "2025-01-03 10:00:00"
            },
            {
                "id": 4,
                "topic": "DP",
                "mistake": "Incorrect logic",
                "attempted_at": "2025-01-04 10:00:00"
            },
            {
                "id": 5,
                "topic": "DP",
                "mistake": "Incorrect logic",
                "attempted_at": "2025-01-05 10:00:00"
            },
            {
                "id": 6,
                "topic": "Trees",
                "mistake": "None",
                "attempted_at": "2025-01-06 10:00:00"
            }
        ]

    # --------------------------------------
    # CLASSIFICATION
    # --------------------------------------

    def test_classify_mistake(self):

        self.assertEqual(
            classify_mistake("Missed edge case"),
            "Edge Case Handling"
        )

        self.assertEqual(
            classify_mistake("Incorrect logic"),
            "Logical Reasoning"
        )

    def test_unknown_mistake(self):

        self.assertEqual(
            classify_mistake("Unknown category"),
            "Unclassified"
        )

    def test_none_mistake(self):

        self.assertIsNone(
            classify_mistake("None")
        )

        self.assertIsNone(
            classify_mistake(None)
        )

    def test_prepare_mistake_data(self):

        df = prepare_mistake_data(self.attempts)

        self.assertEqual(len(df), 6)

        self.assertIn("pattern", df.columns)

    def test_pattern_statistics(self):

        stats = get_pattern_statistics(
            self.attempts
        )

        edge = stats[
            stats["pattern"] == "Edge Case Handling"
        ].iloc[0]

        self.assertEqual(
            edge["occurrences"], 3
        )

        self.assertEqual(
            edge["affected_topics"], 2
        )

    def test_topic_pattern_statistics(self):

        result = get_topic_pattern_statistics(
            self.attempts
        )

        self.assertFalse(result.empty)

        arrays = result[
            (result["topic"] == "Arrays")
            & (result["pattern"] == "Edge Case Handling")
        ]

        self.assertEqual(
            int(arrays.iloc[0]["occurrences"]), 2
        )

    def test_pattern_summary(self):

        result = get_mistake_pattern_summary(
            self.attempts
        )

        self.assertEqual(result["total_attempts"], 6)
        self.assertEqual(result["mistake_attempts"], 5)

        self.assertEqual(
            result["most_common_pattern"],
            "Edge Case Handling"
        )

    # --------------------------------------
    # RECURRING WEAKNESSES
    # --------------------------------------

    def test_recurring_patterns(self):

        result = get_recurring_patterns(
            self.attempts
        )

        self.assertEqual(len(result), 2)

        edge = result[
            result["pattern"] == "Edge Case Handling"
        ].iloc[0]

        self.assertEqual(edge["priority"], "High")
        self.assertEqual(edge["status"], "Recurring")

    def test_pattern_topic_details(self):

        result = get_pattern_topic_details(
            self.attempts
        )

        self.assertFalse(result.empty)

        self.assertIn("topic", result.columns)

    def test_recurring_summary(self):

        result = get_recurring_weakness_summary(
            self.attempts
        )

        self.assertEqual(result["recurring_patterns"], 2)
        self.assertEqual(result["high_priority_patterns"], 1)

    # --------------------------------------
    # PATTERN TRENDS
    # --------------------------------------

    def test_weekly_pattern_trends(self):

        result = get_weekly_pattern_trends(
            self.attempts
        )

        self.assertFalse(result.empty)

        self.assertIn("error_rate", result.columns)

    def test_empty_pattern_trends(self):

        result = get_weekly_pattern_trends([])

        self.assertTrue(result.empty)

    def test_period_comparison(self):

        attempts = []

        for index in range(14):

            day = index + 1

            attempts.append({
                "id": index + 1,
                "topic": "Arrays",
                "mistake": "Missed edge case",
                "attempted_at": (
                    f"2025-01-{day:02d} 10:00:00"
                )
            })

        for index in range(14):

            day = index + 15

            attempts.append({
                "id": index + 15,
                "topic": "Arrays",
                "mistake": (
                    "None"
                    if index >= 10
                    else "Missed edge case"
                ),
                "attempted_at": (
                    f"2025-01-{day:02d} 10:00:00"
                )
            })

        result = compare_pattern_periods(attempts)

        self.assertTrue(result["available"])

        edge = result["patterns"][
            result["patterns"]["pattern"]
            == "Edge Case Handling"
        ].iloc[0]

        self.assertEqual(
            edge["previous_rate"], 100
        )

        self.assertEqual(
            edge["current_rate"], 71.43
        )

        self.assertEqual(
            edge["status"], "Improving"
        )

    def test_combined_pattern_trends(self):

        result = get_pattern_trend_insights(
            self.attempts
        )

        self.assertIn("weekly", result)
        self.assertIn("comparison", result)

    # --------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------

    def test_mistake_recommendations(self):

        result = get_mistake_recommendations(
            self.attempts
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(
            result[0]["pattern"],
            "Edge Case Handling"
        )

        self.assertEqual(
            result[0]["priority"],
            "High"
        )

        self.assertIn(
            "action",
            result[0]
        )

    def test_learning_insights(self):

        result = get_mistake_learning_insights(
            self.attempts
        )

        self.assertEqual(
            result["most_common_pattern"],
            "Edge Case Handling"
        )

        self.assertEqual(
            result["recurring_count"], 2
        )

        self.assertEqual(
            result["high_priority_count"], 1
        )

    def test_empty_recommendations(self):

        self.assertEqual(
            get_mistake_recommendations([]),
            []
        )

        result = get_mistake_learning_insights([])

        self.assertIsNone(
            result["most_common_pattern"]
        )

        self.assertEqual(
            result["recurring_count"], 0
        )


if __name__ == "__main__":
    unittest.main()
