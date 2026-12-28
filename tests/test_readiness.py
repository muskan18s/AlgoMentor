
import unittest

from services.readiness import (
    get_performance_status,
    calculate_dsa_score,
    calculate_core_cs_score,
    calculate_aptitude_score,
    calculate_interview_score,
    get_readiness_recommendations,
    calculate_internship_readiness
)


class TestInternshipReadiness(unittest.TestCase):

    def setUp(self):

        self.attempts = [
            {"independent": 1, "solved": 1},
            {"independent": 1, "solved": 1},
            {"independent": 0, "solved": 0}
        ]

        self.cs_topics = [
            {"status": "Completed", "confidence": 4},
            {"status": "Completed", "confidence": 3},
            {"status": "In Progress", "confidence": 2},
            {"status": "Not Started", "confidence": 5}
        ]

        self.aptitude_attempts = [
            {"total_questions": 10, "correct_answers": 8},
            {"total_questions": 10, "correct_answers": 7}
        ]

        self.interview_responses = [
            {"self_rating": 4, "outcome": "Strong"},
            {"self_rating": 5, "outcome": "Partial"}
        ]

    def test_performance_status(self):

        self.assertEqual(
            get_performance_status(None),
            "Not Started"
        )

        self.assertEqual(
            get_performance_status(30),
            "Early Stage"
        )

        self.assertEqual(
            get_performance_status(50),
            "Needs Improvement"
        )

        self.assertEqual(
            get_performance_status(70),
            "Developing"
        )

        self.assertEqual(
            get_performance_status(90),
            "Strong"
        )

    def test_dsa_score(self):

        score, details = calculate_dsa_score(
            self.attempts
        )

        self.assertAlmostEqual(score, 66.67, places=2)
        self.assertEqual(details["total_attempts"], 3)
        self.assertEqual(details["known_outcomes"], 3)

    def test_dsa_unknown_outcomes(self):

        attempts = [
            {"independent": 1, "solved": None},
            {"independent": 0, "solved": None}
        ]

        score, details = calculate_dsa_score(attempts)

        self.assertEqual(score, 50.0)
        self.assertIsNone(details["success_rate"])

    def test_core_cs_score(self):

        score, details = calculate_core_cs_score(
            self.cs_topics
        )

        self.assertEqual(score, 56.0)
        self.assertEqual(details["completed"], 2)
        self.assertEqual(details["total_topics"], 4)

    def test_aptitude_score(self):

        score, details = calculate_aptitude_score(
            self.aptitude_attempts
        )

        self.assertEqual(score, 75.0)
        self.assertEqual(details["total_questions"], 20)
        self.assertEqual(details["correct_answers"], 15)

    def test_interview_score(self):

        score, details = calculate_interview_score(
            self.interview_responses
        )

        self.assertEqual(score, 78.0)
        self.assertEqual(details["total_answers"], 2)

    def test_empty_data(self):

        score, _ = calculate_dsa_score([])
        self.assertIsNone(score)

        score, _ = calculate_core_cs_score([])
        self.assertIsNone(score)

        score, _ = calculate_aptitude_score([])
        self.assertIsNone(score)

        score, _ = calculate_interview_score([])
        self.assertIsNone(score)

    def test_missing_domains_are_excluded(self):

        result = calculate_internship_readiness(
            self.attempts,
            [],
            [],
            []
        )

        self.assertEqual(
            result["overall_score"], 66.67
        )

        self.assertEqual(
            result["available_weight"], 35
        )

        self.assertEqual(
            result["domains"]["Core CS"]["status"],
            "Not Started"
        )

    def test_overall_readiness_score(self):

        result = calculate_internship_readiness(
            self.attempts,
            self.cs_topics,
            self.aptitude_attempts,
            self.interview_responses
        )

        self.assertEqual(
            result["overall_score"], 67.93
        )

        self.assertEqual(
            result["available_weight"], 100
        )

        self.assertEqual(
            result["overall_status"], "Developing"
        )

    def test_readiness_recommendations(self):

        result = calculate_internship_readiness(
            self.attempts,
            self.cs_topics,
            self.aptitude_attempts,
            self.interview_responses
        )

        recommendations = result["recommendations"]

        self.assertEqual(len(recommendations), 4)

        self.assertTrue(
            all("message" in item for item in recommendations)
        )

    def test_no_data_readiness(self):

        result = calculate_internship_readiness(
            [],
            [],
            [],
            []
        )

        self.assertIsNone(result["overall_score"])
        self.assertEqual(result["available_weight"], 0)
        self.assertEqual(result["overall_status"], "Not Started")
        self.assertEqual(len(result["recommendations"]), 4)


if __name__ == "__main__":
    unittest.main()
