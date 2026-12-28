import unittest

from services.core_cs import (
    get_cs_overall_statistics,
    get_subject_statistics,
    get_topics_needing_attention,
    get_core_cs_insights
)


class TestCoreCSAnalytics(unittest.TestCase):

    def setUp(self):
        self.topics = [
            {
                "id": 1,
                "subject": "OS",
                "topic": "Process Management",
                "status": "Completed",
                "confidence": 5
            },
            {
                "id": 2,
                "subject": "OS",
                "topic": "Deadlocks",
                "status": "In Progress",
                "confidence": 2
            },
            {
                "id": 3,
                "subject": "DBMS",
                "topic": "Normalization",
                "status": "Not Started",
                "confidence": 3
            },
            {
                "id": 4,
                "subject": "OOP",
                "topic": "Inheritance",
                "status": "Completed",
                "confidence": 4
            }
        ]

    def test_overall_statistics(self):
        stats = get_cs_overall_statistics(self.topics)

        self.assertEqual(stats["total_topics"], 4)
        self.assertEqual(stats["completed"], 2)
        self.assertEqual(stats["in_progress"], 1)
        self.assertEqual(stats["not_started"], 1)
        self.assertEqual(stats["completion_rate"], 50.0)
        self.assertEqual(stats["average_confidence"], 3.5)

    def test_subject_statistics(self):
        stats = get_subject_statistics(self.topics)

        self.assertEqual(len(stats), 4)

        os_stats = stats[
            stats["subject"] == "OS"
        ].iloc[0]

        self.assertEqual(os_stats["total_topics"], 2)
        self.assertEqual(os_stats["completed"], 1)
        self.assertEqual(os_stats["completion_rate"], 50.0)

    def test_attention_topics(self):
        attention = get_topics_needing_attention(
            self.topics
        )

        self.assertEqual(len(attention), 2)

        deadlocks = attention[
            attention["topic"] == "Deadlocks"
        ].iloc[0]

        self.assertEqual(deadlocks["priority"], "High")

    def test_empty_data(self):
        stats = get_cs_overall_statistics([])

        self.assertEqual(stats["total_topics"], 0)
        self.assertEqual(stats["completion_rate"], 0)

    def test_combined_insights(self):
        insights = get_core_cs_insights(self.topics)

        self.assertIn("overall", insights)
        self.assertIn("subjects", insights)
        self.assertIn("attention", insights)

    def test_completed_topics_not_in_attention(self):
        attention = get_topics_needing_attention(
            self.topics
        )

        self.assertNotIn(
            "Process Management",
            attention["topic"].tolist()
        )


if __name__ == "__main__":
    unittest.main()