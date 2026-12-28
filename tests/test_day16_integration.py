import tempfile
import unittest
from pathlib import Path

from database import db
from services.analytics import get_overall_statistics, get_topic_statistics
from services.weakness import get_topic_weakness
from services.revision import schedule_first_revision, finish_revision
from services.readiness import calculate_internship_readiness


class TestDay16Integration(unittest.TestCase):
    """Cross-module tests using an isolated SQLite database."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        db.DB_PATH = Path(self.temp_dir.name) / "integration.db"
        db.initialize_database()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def _add_dsa_records(self):
        problem_id = db.add_problem(
            "Two Sum", "LeetCode", "Arrays", "Easy"
        )
        db.add_attempt(
            problem_id, 20, True, "Hash Map", "None",
            "Solved independently.", solved=True
        )
        db.add_attempt(
            problem_id, 35, False, "Brute Force",
            "Time complexity too high",
            "Needed a hint.", solved=True
        )
        db.add_attempt(
            problem_id, 45, False, "Nested Loops",
            "Incorrect approach",
            "Could not solve independently.", solved=False
        )
        return problem_id

    def test_problem_attempt_database_to_analytics(self):
        self._add_dsa_records()

        problems = db.get_all_problems()
        attempts = db.get_all_attempts()

        self.assertEqual(len(problems), 1)
        self.assertEqual(len(attempts), 3)
        self.assertEqual(attempts[0]["title"], "Two Sum")

        stats = get_overall_statistics(attempts, problems)
        self.assertEqual(stats["total_problems"], 1)
        self.assertEqual(stats["total_attempts"], 3)
        self.assertEqual(stats["independent_attempts"], 1)

        topic_stats = get_topic_statistics(attempts)
        self.assertEqual(topic_stats.iloc[0]["topic"], "Arrays")
        self.assertEqual(topic_stats.iloc[0]["total_attempts"], 3)

    def test_attempts_to_weakness_detection(self):
        self._add_dsa_records()
        attempts = db.get_all_attempts()

        weakness = get_topic_weakness(attempts)

        self.assertEqual(len(weakness), 1)
        self.assertEqual(weakness.iloc[0]["topic"], "Arrays")
        self.assertEqual(weakness.iloc[0]["total_attempts"], 3)
        self.assertIsNotNone(weakness.iloc[0]["weakness_score"])

    def test_problem_to_revision_scheduler(self):
        problem_id = self._add_dsa_records()

        first_task_id = schedule_first_revision(problem_id)
        self.assertIsNotNone(first_task_id)

        # A second scheduling call must not create a duplicate pending task.
        duplicate_id = schedule_first_revision(problem_id)
        self.assertIsNone(duplicate_id)

        result = finish_revision(first_task_id, "independent")
        self.assertEqual(result["problem_id"], problem_id)
        self.assertEqual(result["next_interval"], 3)

        tasks = db.get_revision_tasks()
        self.assertEqual(len(tasks), 2)

        completed = [task for task in tasks if task["status"] == "completed"]
        pending = [task for task in tasks if task["status"] == "pending"]
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0]["result"], "independent")
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["interval_days"], 3)

    def test_readiness_uses_database_records_across_domains(self):
        self._add_dsa_records()

        db.add_cs_topic(
            "OS", "Process Management",
            status="Completed", confidence=4
        )
        aptitude_topic_id = db.add_aptitude_topic(
            "Quantitative Aptitude", "Percentages"
        )
        db.add_aptitude_attempt(
            aptitude_topic_id, 20, 15, 30
        )

        question_id = db.add_interview_question(
            "DSA", "", "Arrays", "Explain Two Sum", "Easy"
        )
        session_id = db.add_interview_session(
            "DSA", 30, 4
        )
        db.add_interview_response(
            session_id, question_id,
            "Used a hash map.", 4, "Strong"
        )

        result = calculate_internship_readiness(
            db.get_all_attempts(),
            db.get_cs_topics(),
            db.get_aptitude_attempts(),
            db.get_interview_responses()
        )

        self.assertIsNotNone(result["overall_score"])
        self.assertEqual(result["available_weight"], 100)
        self.assertEqual(result["domains"]["DSA"]["details"]["total_attempts"], 3)
        self.assertEqual(result["domains"]["Aptitude"]["details"]["total_questions"], 20)
        self.assertEqual(result["domains"]["Mock Interviews"]["details"]["total_answers"], 1)
        self.assertEqual(len(result["recommendations"]), 4)

    def test_empty_database_returns_empty_records_and_not_started_readiness(self):
        self.assertEqual(db.get_all_problems(), [])
        self.assertEqual(db.get_all_attempts(), [])
        self.assertEqual(db.get_revision_tasks(), [])
        self.assertEqual(db.get_cs_topics(), [])
        self.assertEqual(db.get_aptitude_attempts(), [])
        self.assertEqual(db.get_interview_responses(), [])

        result = calculate_internship_readiness([], [], [], [])
        self.assertIsNone(result["overall_score"])
        self.assertEqual(result["overall_status"], "Not Started")
        self.assertEqual(result["available_weight"], 0)

    def test_unknown_solve_outcomes_are_preserved_in_readiness(self):
        problem_id = db.add_problem(
            "Binary Search", "LeetCode", "Binary Search", "Easy"
        )
        db.add_attempt(
            problem_id, 15, True, "Binary Search",
            "None", "Outcome not recorded."
        )

        attempts = db.get_all_attempts()
        self.assertIsNone(attempts[0]["solved"])

        result = calculate_internship_readiness(
            attempts, [], [], []
        )
        self.assertEqual(
            result["domains"]["DSA"]["details"]["known_outcomes"], 0
        )
        self.assertEqual(result["domains"]["DSA"]["score"], 100.0)

    def test_invalid_foreign_key_is_rejected(self):
        with self.assertRaises(Exception):
            db.add_attempt(
                99999, 10, True, "Approach", "None",
                solved=True
            )

    def test_revision_rejects_invalid_completion_result(self):
        problem_id = db.add_problem(
            "Valid Parent", "LeetCode", "Arrays", "Easy"
        )
        task_id = db.add_revision_task(
            problem_id, "2099-01-01", 1
        )

        with self.assertRaises(ValueError):
            db.complete_revision_task(task_id, "maybe")

        task = next(
            item for item in db.get_revision_tasks()
            if item["id"] == task_id
        )
        self.assertEqual(task["status"], "pending")


if __name__ == "__main__":
    unittest.main()
