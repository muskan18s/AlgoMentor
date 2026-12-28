
import sqlite3
import unittest

from services.performance import benchmark_query


class TestDatabaseBenchmark(unittest.TestCase):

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

    def test_problem_query_benchmark(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems",
            iterations=10
        )

        self.assertEqual(result["iterations"], 10)
        self.assertGreaterEqual(result["average_ms"], 0)

    def test_filtered_query_benchmark(self):
        result = benchmark_query(
            self.conn,
            "SELECT * FROM problems WHERE title = ?",
            params=("Two Sum",),
            iterations=10
        )

        self.assertEqual(result["iterations"], 10)

    def test_aggregate_query_benchmark(self):
        result = benchmark_query(
            self.conn,
            "SELECT COUNT(*) FROM problems",
            iterations=10
        )

        self.assertGreaterEqual(result["maximum_ms"], 0)


if __name__ == "__main__":
    unittest.main()
