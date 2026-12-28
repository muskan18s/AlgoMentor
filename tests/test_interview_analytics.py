
import unittest
import pandas as pd

from services.interview_analytics import (
    prepare_interview_data,
    get_overall_interview_statistics,
    get_category_statistics,
    get_question_statistics,
    get_questions_to_revisit,
    get_interview_insights
)


class TestInterviewAnalytics(unittest.TestCase):

    def setUp(self):
        self.responses = [
            {
                "id": 1,
                "question_id": 101,
                "category": "DSA",
                "topic": "Arrays",
                "question": "Explain Two Sum.",
                "self_rating": 2,
                "outcome": "Partial",
                "needs_revisit": 1
            },
            {
                "id": 2,
                "question_id": 101,
                "category": "DSA",
                "topic": "Arrays",
                "question": "Explain Two Sum.",
                "self_rating": 4,
                "outcome": "Strong",
                "needs_revisit": 0
            },
            {
                "id": 3,
                "question_id": 102,
                "category": "Core CS",
                "topic": "Processes",
                "question": "What is a process?",
                "self_rating": 3,
                "outcome": "Partial",
                "needs_revisit": 1
            },
            {
                "id": 4,
                "question_id": 103,
                "category": "Behavioural",
                "topic": "Teamwork",
                "question": "Describe a team challenge.",
                "self_rating": 5,
                "outcome": "Strong",
                "needs_revisit": 0
            }
        ]

        self.sessions = [
            {
                "id": 1,
                "overall_rating": 4
            },
            {
                "id": 2,
                "overall_rating": 5
            }
        ]

    def test_prepare_interview_data(self):
        df = prepare_interview_data(self.responses)

        self.assertEqual(len(df), 4)

    def test_invalid_data(self):
        df = prepare_interview_data([
            {"id": 1, "question": "Incomplete"}
        ])

        self.assertTrue(df.empty)

    def test_overall_statistics(self):
        stats = get_overall_interview_statistics(
            self.responses,
            self.sessions
        )

        self.assertEqual(stats["total_sessions"], 2)
        self.assertEqual(stats["total_questions"], 4)
        self.assertEqual(stats["unique_questions"], 3)
        self.assertEqual(stats["average_session_rating"], 4.5)
        self.assertEqual(stats["average_answer_rating"], 3.5)
        self.assertEqual(stats["strong_answers"], 2)
        self.assertEqual(stats["partial_answers"], 2)
        self.assertEqual(stats["needs_work_answers"], 0)
        self.assertEqual(stats["revisit_questions"], 2)

    def test_category_statistics(self):
        df = get_category_statistics(self.responses)

        self.assertEqual(len(df), 3)

        dsa = df[df["category"] == "DSA"].iloc[0]

        self.assertEqual(dsa["total_attempts"], 2)
        self.assertEqual(dsa["average_rating"], 3.0)
        self.assertEqual(dsa["strong"], 1)
        self.assertEqual(dsa["partial"], 1)

    def test_question_statistics(self):
        df = get_question_statistics(self.responses)

        self.assertEqual(len(df), 3)

        two_sum = df[
            df["question_id"] == 101
        ].iloc[0]

        self.assertEqual(two_sum["total_attempts"], 2)
        self.assertEqual(two_sum["average_rating"], 3.0)
        self.assertEqual(two_sum["latest_outcome"], "Strong")
        self.assertEqual(two_sum["needs_revisit"], 0)

    def test_questions_to_revisit(self):
        df = get_questions_to_revisit(self.responses)

        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["question_id"], 102)

    def test_empty_data(self):
        stats = get_overall_interview_statistics([], [])

        self.assertEqual(stats["total_sessions"], 0)
        self.assertEqual(stats["total_questions"], 0)
        self.assertEqual(stats["average_answer_rating"], 0)

        self.assertTrue(
            get_category_statistics([]).empty
        )

        self.assertTrue(
            get_question_statistics([]).empty
        )

        self.assertTrue(
            get_questions_to_revisit([]).empty
        )

    def test_combined_insights(self):
        insights = get_interview_insights(
            self.responses,
            self.sessions
        )

        self.assertIn("overall", insights)
        self.assertIn("categories", insights)
        self.assertIn("questions", insights)
        self.assertIn("revisit", insights)

        self.assertEqual(
            insights["overall"]["total_questions"], 4
        )


if __name__ == "__main__":
    unittest.main()
