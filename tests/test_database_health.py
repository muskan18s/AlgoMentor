
import sqlite3
import unittest

from services.database_health import run_database_health_check


class TestDatabaseHealth(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON")

        self.conn.execute("""
            CREATE TABLE problems (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL
            )
        """)

        self.conn.execute("""
            CREATE TABLE attempts (
                id INTEGER PRIMARY KEY,
                problem_id INTEGER,
                FOREIGN KEY(problem_id) REFERENCES problems(id)
            )
        """)

        self.conn.execute(
            "INSERT INTO problems (title) VALUES (?)",
            ("Two Sum",)
        )

        self.conn.execute(
            "INSERT INTO attempts (problem_id) VALUES (?)",
            (1,)
        )

        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_healthy_database(self):
        result = run_database_health_check(self.conn)

        self.assertEqual(result["status"], "Healthy")
        self.assertEqual(result["integrity"], "ok")

    def test_table_names(self):
        result = run_database_health_check(self.conn)

        self.assertIn("problems", result["tables"])
        self.assertIn("attempts", result["tables"])

    def test_table_record_counts(self):
        result = run_database_health_check(self.conn)

        self.assertEqual(result["table_counts"]["problems"], 1)
        self.assertEqual(result["table_counts"]["attempts"], 1)

    def test_total_record_count(self):
        result = run_database_health_check(self.conn)

        self.assertEqual(result["total_records"], 2)

    def test_no_foreign_key_violations(self):
        result = run_database_health_check(self.conn)

        self.assertEqual(result["foreign_key_violations"], 0)

    def test_foreign_key_violation_detected(self):
        self.conn.execute("PRAGMA foreign_keys = OFF")

        self.conn.execute(
            "INSERT INTO attempts (problem_id) VALUES (?)",
            (999,)
        )

        self.conn.commit()
        self.conn.execute("PRAGMA foreign_keys = ON")

        result = run_database_health_check(self.conn)

        self.assertEqual(result["status"], "Issues Found")
        self.assertEqual(result["foreign_key_violations"], 1)


if __name__ == "__main__":
    unittest.main()
