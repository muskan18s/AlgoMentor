import unittest

from services.aptitude import (
    get_overall_aptitude_statistics,
    get_section_statistics,
    get_topic_statistics,
    get_topics_needing_attention,
    get_aptitude_insights
)


class TestAptitudeAnalytics(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {
                "id": 1,
                "topic_id": 1,
                "section": "Quantitative Aptitude",
                "topic": "Percentages",
                "total_questions": 10,
                "correct_answers": 8,
                "time_taken": 15
            },
            {
                "id": 2,
                "topic_id": 1,
                "section": "Quantitative Aptitude",
                "topic": "Percentages",
                "total_questions": 10,
                "correct_answers": 9,
                "time_taken": 12
            },
            {
                "id": 3,
                "topic_id": 2,
                "section": "Logical Reasoning",
                "topic": "Number Series",
                "total_questions": 5,
                "correct_answers": 1,
                "time_taken": 18
            }
        ]

    def test_overall_statistics(self):

        stats = get_overall_aptitude_statistics(
            self.attempts
        )

        self.assertEqual(stats["total_sessions"], 3)
        self.assertEqual(stats["total_questions"], 25)
        self.assertEqual(stats["correct_answers"], 18)
        self.assertEqual(stats["incorrect_answers"], 7)
        self.assertEqual(stats["accuracy"], 72.0)
        self.assertEqual(
            stats["average_time_per_question"],
            1.8
        )
        self.assertEqual(stats["topics_practised"], 2)

    def test_section_statistics(self):

        stats = get_section_statistics(
            self.attempts
        )

        self.assertEqual(len(stats), 3)

        quantitative = stats[
            stats["section"] == "Quantitative Aptitude"
        ].iloc[0]

        self.assertEqual(
            quantitative["total_questions"],
            20
        )

        self.assertEqual(
            quantitative["accuracy"],
            85.0
        )

    def test_topic_statistics(self):

        stats = get_topic_statistics(
            self.attempts
        )

        self.assertEqual(len(stats), 2)

        percentages = stats[
            stats["topic"] == "Percentages"
        ].iloc[0]

        self.assertEqual(percentages["sessions"], 2)
        self.assertEqual(percentages["accuracy"], 85.0)

    def test_topics_needing_attention(self):

        attention = get_topics_needing_attention(
            self.attempts
        )

        self.assertEqual(len(attention), 1)
        self.assertEqual(
            attention.iloc[0]["topic"],
            "Number Series"
        )
        self.assertEqual(
            attention.iloc[0]["priority"],
            "High"
        )

    def test_empty_data(self):

        stats = get_overall_aptitude_statistics([])

        self.assertEqual(stats["total_sessions"], 0)
        self.assertEqual(stats["total_questions"], 0)
        self.assertEqual(stats["accuracy"], 0.0)

    def test_combined_insights(self):

        insights = get_aptitude_insights(
            self.attempts
        )

        self.assertIn("overall", insights)
        self.assertIn("sections", insights)
        self.assertIn("topics", insights)
        self.assertIn("attention", insights)


if __name__ == "__main__":
    unittest.main()