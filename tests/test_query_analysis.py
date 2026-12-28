
import sqlite3
import unittest

from services.query_analysis import (
    explain_query_plan,
    summarize_query_plan,
)


class TestQueryAnalysis(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(":memory:")

        self.conn.execute("""
            CREATE TABLE problems (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL
            )
        """)

        self.conn.executemany(
            "INSERT INTO problems (title) VALUES (?)",
            [
                ("Two Sum",),
                ("Binary Search",),
                ("Valid Parentheses",),
            ]
        )

        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_explain_returns_list(self):
        plan = explain_query_plan(
            self.conn,
            "SELECT * FROM problems"
        )

        self.assertIsInstance(plan, list)
        self.assertGreater(len(plan), 0)

    def test_plan_contains_details(self):
        plan = explain_query_plan(
            self.conn,
            "SELECT * FROM problems"
        )

        self.assertIn("detail", plan[0])

    def test_summary_returns_expected_keys(self):
        plan = explain_query_plan(
            self.conn,
            "SELECT * FROM problems"
        )

        summary = summarize_query_plan(plan)

        self.assertEqual(
            set(summary.keys()),
            {
                "uses_index",
                "uses_table_scan",
                "steps",
                "details",
            }
        )

    def test_empty_query_rejected(self):
        with self.assertRaises(ValueError):
            explain_query_plan(self.conn, "")


if __name__ == "__main__":
    unittest.main()
