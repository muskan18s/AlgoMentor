
import sqlite3
import unittest

from services.database_indexes import (
    create_database_indexes,
    get_database_indexes,
    INDEX_DEFINITIONS,
)


class TestDatabaseIndexes(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row

        self.conn.executescript("""
            CREATE TABLE problems (
                id INTEGER PRIMARY KEY,
                title TEXT
            );

            CREATE TABLE attempts (
                id INTEGER PRIMARY KEY,
                problem_id INTEGER,
                attempted_at TEXT
            );

            CREATE TABLE revision_tasks (
                id INTEGER PRIMARY KEY,
                status TEXT,
                scheduled_date TEXT
            );

            CREATE TABLE aptitude_attempts (
                id INTEGER PRIMARY KEY,
                topic_id INTEGER,
                practiced_at TEXT
            );

            CREATE TABLE interview_responses (
                id INTEGER PRIMARY KEY,
                session_id INTEGER,
                question_id INTEGER,
                created_at TEXT,
                UNIQUE(session_id, question_id)
            );
        """)

    def tearDown(self):
        self.conn.close()

    def test_create_indexes(self):
        created = create_database_indexes(self.conn)

        self.assertEqual(
            set(created),
            set(INDEX_DEFINITIONS.keys())
        )

    def test_index_count(self):
        create_database_indexes(self.conn)

        indexes = get_database_indexes(self.conn)

        self.assertEqual(len(indexes), 5)

    def test_expected_indexes_exist(self):
        create_database_indexes(self.conn)

        indexes = get_database_indexes(self.conn)

        names = {index["name"] for index in indexes}

        for index_name in INDEX_DEFINITIONS:
            self.assertIn(index_name, names)

    def test_indexes_are_idempotent(self):
        create_database_indexes(self.conn)
        create_database_indexes(self.conn)

        indexes = get_database_indexes(self.conn)

        self.assertEqual(len(indexes), 5)

    def test_index_table_mapping(self):
        create_database_indexes(self.conn)

        indexes = get_database_indexes(self.conn)

        mapping = {
            item["name"]: item["table"]
            for item in indexes
        }

        self.assertEqual(
            mapping["idx_attempts_problem_id"],
            "attempts"
        )

        self.assertEqual(
            mapping["idx_revision_status_date"],
            "revision_tasks"
        )

        self.assertEqual(
            mapping["idx_aptitude_topic_date"],
            "aptitude_attempts"
        )


if __name__ == "__main__":
    unittest.main()
