import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import db
from services.data_quality import run_data_quality_check


class TestDataQuality(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        db.DB_PATH = Path(self.temp_dir.name) / "quality_test.db"
        db.initialize_database()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_healthy_database(self):
        result = run_data_quality_check()
        self.assertEqual(result["status"], "Healthy")
        self.assertEqual(result["failed_checks"], 0)
        self.assertEqual(result["total_checks"], 9)

    def test_blank_problem_title_is_warning(self):
        connection = db.get_connection()
        try:
            connection.execute(
                "INSERT INTO problems (title, platform, topic, difficulty) VALUES (?, ?, ?, ?)",
                ("   ", "Other", "Arrays", "Easy"),
            )
            connection.commit()
            result = run_data_quality_check(connection)
        finally:
            connection.close()
        self.assertEqual(result["status"], "Warnings")
        check = next(item for item in result["checks"] if item["name"] == "Blank problem titles")
        self.assertEqual(check["issue_count"], 1)

    def test_inconsistent_independent_outcome_is_warning(self):
        connection = db.get_connection()
        try:
            cursor = connection.execute(
                "INSERT INTO problems (title, platform, topic, difficulty) VALUES (?, ?, ?, ?)",
                ("Example", "Other", "Arrays", "Easy"),
            )
            connection.execute(
                "INSERT INTO attempts (problem_id, time_taken, independent, approach, mistake, solved) VALUES (?, ?, ?, ?, ?, ?)",
                (cursor.lastrowid, 10, 1, "Approach", "None", 0),
            )
            connection.commit()
            result = run_data_quality_check(connection)
        finally:
            connection.close()
        self.assertEqual(result["status"], "Warnings")
        check = next(item for item in result["checks"] if item["name"] == "Inconsistent independent outcomes")
        self.assertEqual(check["issue_count"], 1)

    def test_foreign_key_violation_is_error(self):
        connection = db.get_connection()
        try:
            connection.execute("PRAGMA foreign_keys = OFF")
            connection.execute(
                "INSERT INTO attempts (problem_id, time_taken, independent, approach, mistake, solved) VALUES (?, ?, ?, ?, ?, ?)",
                (99999, 10, 0, "Approach", "None", 0),
            )
            connection.commit()
            result = run_data_quality_check(connection)
        finally:
            connection.close()
        self.assertEqual(result["status"], "Issues Found")
        check = next(item for item in result["checks"] if item["name"] == "Foreign-key relationships")
        self.assertEqual(check["issue_count"], 1)

    def test_unknown_solve_outcome_is_not_flagged(self):
        problem_id = db.add_problem("Unknown outcome", "Other", "Arrays", "Easy")
        db.add_attempt(problem_id, 15, False, "Tried approach", "None", solved=None)
        result = run_data_quality_check()
        check = next(item for item in result["checks"] if item["name"] == "Inconsistent independent outcomes")
        self.assertEqual(check["issue_count"], 0)

    def test_supplied_connection_remains_open(self):
        connection = db.get_connection()
        try:
            run_data_quality_check(connection)
            self.assertEqual(connection.execute("SELECT 1").fetchone()[0], 1)
        finally:
            connection.close()

    def test_missing_required_tables_are_reported(self):
        connection = sqlite3.connect(":memory:")
        try:
            result = run_data_quality_check(connection)
        finally:
            connection.close()
        self.assertEqual(result["status"], "Issues Found")
        check = next(item for item in result["checks"] if item["name"] == "Required database tables")
        self.assertEqual(check["issue_count"], 10)

    def test_check_does_not_modify_records(self):
        db.add_problem("Keep this record", "Other", "Arrays", "Easy")
        before = len(db.get_all_problems())
        run_data_quality_check()
        after = len(db.get_all_problems())
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
