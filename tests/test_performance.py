
import sqlite3
import unittest

from services.performance import benchmark_query


class TestPerformance(unittest.TestCase):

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
                ("Merge Sorted Array",),
            ]
        )

        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_benchmark_returns_all_metrics(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems",
            iterations=5
        )

        expected_keys = {
            "iterations",
            "average_ms",
            "minimum_ms",
            "maximum_ms",
            "median_ms",
        }

        self.assertEqual(set(result.keys()), expected_keys)

    def test_iteration_count(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems",
            iterations=7
        )

        self.assertEqual(result["iterations"], 7)

    def test_execution_times_are_non_negative(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems",
            iterations=5
        )

        self.assertGreaterEqual(result["average_ms"], 0)
        self.assertGreaterEqual(result["minimum_ms"], 0)
        self.assertGreaterEqual(result["maximum_ms"], 0)
        self.assertGreaterEqual(result["median_ms"], 0)

    def test_invalid_iterations_zero(self):
        with self.assertRaises(ValueError):
            benchmark_query(
                self.conn,
                "SELECT * FROM problems",
                iterations=0
            )

    def test_invalid_iterations_negative(self):
        with self.assertRaises(ValueError):
            benchmark_query(
                self.conn,
                "SELECT * FROM problems",
                iterations=-1
            )

    def test_invalid_query(self):
        with self.assertRaises(ValueError):
            benchmark_query(
                self.conn,
                "",
                iterations=5
            )

    def test_query_with_parameters(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems WHERE title = ?",
            params=("Two Sum",),
            iterations=5
        )

        self.assertEqual(result["iterations"], 5)


if __name__ == "__main__":
    unittest.main()
