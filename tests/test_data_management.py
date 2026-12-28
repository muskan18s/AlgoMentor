
import csv
import io
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from database import db
from services.data_management import (
    EXPORT_TABLES,
    get_export_tables,
    export_table_to_csv,
    export_all_tables_to_zip,
    create_database_backup,
    get_database_statistics,
    get_total_record_count,
)


class TestDataManagement(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH

        db.DB_PATH = Path(self.temp_dir.name) / "test_algomentor.db"

        db.initialize_database()

        conn = db.get_connection()

        try:
            conn.execute("""
                INSERT INTO problems (
                    title,
                    platform,
                    topic,
                    difficulty,
                    url
                )
                VALUES (
                    'Two Sum',
                    'LeetCode',
                    'Arrays',
                    'Easy',
                    'https://leetcode.com/problems/two-sum/'
                )
            """)

            conn.commit()

        finally:
            conn.close()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_get_export_tables(self):
        tables = get_export_tables()

        self.assertEqual(tables, EXPORT_TABLES)
        self.assertIn("problems", tables)
        self.assertIn("attempts", tables)
        self.assertIn("recommendation_experiments", tables)

    def test_export_table_to_csv(self):
        result = export_table_to_csv("problems")

        self.assertIsInstance(result, str)
        self.assertIn("title", result)
        self.assertIn("Two Sum", result)

    def test_export_invalid_table(self):
        with self.assertRaises(ValueError):
            export_table_to_csv("unknown_table")

    def test_export_all_tables_to_zip(self):
        result = export_all_tables_to_zip()

        self.assertIsInstance(result, bytes)

        with zipfile.ZipFile(io.BytesIO(result)) as archive:
            names = archive.namelist()

            self.assertEqual(
                len(names),
                len(EXPORT_TABLES)
            )

            self.assertIn("problems.csv", names)
            self.assertIn("attempts.csv", names)

            problems_csv = archive.read(
                "problems.csv"
            ).decode("utf-8-sig")

            self.assertIn("Two Sum", problems_csv)

    def test_create_database_backup(self):
        result = create_database_backup()

        self.assertIsInstance(result, bytes)
        self.assertTrue(
            result.startswith(b"SQLite format 3")
        )

        # Verify that the downloaded backup can be opened.
        backup_path = (
            Path(self.temp_dir.name) / "restored_test.db"
        )

        backup_path.write_bytes(result)

        conn = sqlite3.connect(str(backup_path))

        try:
            row = conn.execute(
                "SELECT title FROM problems"
            ).fetchone()

            self.assertEqual(row[0], "Two Sum")

        finally:
            conn.close()

    def test_database_statistics(self):
        statistics = get_database_statistics()

        self.assertEqual(statistics["problems"], 1)
        self.assertEqual(statistics["attempts"], 0)

        self.assertEqual(
            set(statistics.keys()),
            set(EXPORT_TABLES)
        )

    def test_total_record_count(self):
        total = get_total_record_count()

        self.assertEqual(total, 1)


if __name__ == "__main__":
    unittest.main()
