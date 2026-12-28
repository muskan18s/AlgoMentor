import unittest
import tempfile
import os

from database import db


class TestCoreCSDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(
            suffix=".db",
            delete=False
        )
        self.temp_file.close()

        self.original_path = db.DB_PATH
        db.DB_PATH = self.temp_file.name

        db.initialize_database()

    def tearDown(self):
        db.DB_PATH = self.original_path
        os.remove(self.temp_file.name)

    def test_add_topic(self):
        topic_id = db.add_cs_topic(
            "OS",
            "Process Management"
        )

        self.assertIsInstance(topic_id, int)

    def test_get_topics(self):
        db.add_cs_topic("DBMS", "Normalization")

        topics = db.get_cs_topics()

        self.assertEqual(len(topics), 1)
        self.assertEqual(topics[0]["topic"], "Normalization")

    def test_duplicate_topic(self):
        db.add_cs_topic("OS", "Deadlocks")

        with self.assertRaises(ValueError):
            db.add_cs_topic("OS", "Deadlocks")

    def test_same_topic_different_subject(self):
        db.add_cs_topic("OS", "Indexing")
        db.add_cs_topic("DBMS", "Indexing")

        topics = db.get_cs_topics()

        self.assertEqual(len(topics), 2)

    def test_update_topic(self):
        topic_id = db.add_cs_topic("OOP", "Inheritance")

        updated = db.update_cs_topic(
            topic_id,
            "Completed",
            5,
            "Revised all types of inheritance.",
            "2026-12-18"
        )

        self.assertTrue(updated)

        topics = db.get_cs_topics()

        self.assertEqual(topics[0]["status"], "Completed")
        self.assertEqual(topics[0]["confidence"], 5)

    def test_delete_topic(self):
        topic_id = db.add_cs_topic("OS", "Scheduling")

        deleted = db.delete_cs_topic(topic_id)

        self.assertTrue(deleted)
        self.assertEqual(len(db.get_cs_topics()), 0)

    def test_invalid_confidence(self):
        with self.assertRaises(ValueError):
            db.add_cs_topic(
                "OS",
                "Memory Management",
                confidence=6
            )

    def test_invalid_subject(self):
        with self.assertRaises(ValueError):
            db.add_cs_topic("Mathematics", "Calculus")


if __name__ == "__main__":
    unittest.main()