
import unittest
import tempfile
from pathlib import Path

from database import db


class TestAlgoMentorDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        db.DB_PATH = Path(self.temp_dir.name) / "test.db"

        db.initialize_database()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_problem(self):

        problem_id = db.add_problem(
            "Two Sum",
            "LeetCode",
            "Arrays",
            "Easy"
        )

        problems = db.get_all_problems()

        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0]["title"], "Two Sum")
        self.assertEqual(problems[0]["id"], problem_id)

    def test_add_attempt(self):

        problem_id = db.add_problem(
            "Two Sum",
            "LeetCode",
            "Arrays",
            "Easy"
        )

        db.add_attempt(
            problem_id,
            20,
            True,
            "Hash Map",
            "None",
            "Used a dictionary."
        )

        attempts = db.get_all_attempts()

        self.assertEqual(len(attempts), 1)
        self.assertEqual(attempts[0]["title"], "Two Sum")
        self.assertEqual(attempts[0]["time_taken"], 20)
        self.assertEqual(attempts[0]["independent"], 1)

    def test_multiple_attempts(self):

        problem_id = db.add_problem(
            "Two Sum",
            "LeetCode",
            "Arrays",
            "Easy"
        )

        for approach in ["Brute Force", "Hash Map"]:

            db.add_attempt(
                problem_id,
                20,
                True,
                approach,
                "None"
            )

        attempts = db.get_all_attempts()

        self.assertEqual(len(attempts), 2)


if __name__ == "__main__":
    unittest.main()
