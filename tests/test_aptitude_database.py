import unittest
import tempfile
import os

from database import db


class TestAptitudeDatabase(unittest.TestCase):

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

        topic_id = db.add_aptitude_topic(
            "Quantitative Aptitude",
            "Percentages"
        )

        self.assertIsInstance(topic_id, int)

    def test_get_topics(self):

        db.add_aptitude_topic(
            "Logical Reasoning",
            "Number Series"
        )

        topics = db.get_aptitude_topics()

        self.assertEqual(len(topics), 1)
        self.assertEqual(
            topics[0]["topic"],
            "Number Series"
        )

    def test_duplicate_topic(self):

        db.add_aptitude_topic(
            "Verbal Ability",
            "Grammar"
        )

        with self.assertRaises(ValueError):

            db.add_aptitude_topic(
                "Verbal Ability",
                "Grammar"
            )

    def test_same_topic_different_sections(self):

        db.add_aptitude_topic(
            "Quantitative Aptitude",
            "Probability"
        )

        db.add_aptitude_topic(
            "Logical Reasoning",
            "Probability"
        )

        self.assertEqual(
            len(db.get_aptitude_topics()),
            2
        )

    def test_add_attempt(self):

        topic_id = db.add_aptitude_topic(
            "Quantitative Aptitude",
            "Percentages"
        )

        attempt_id = db.add_aptitude_attempt(
            topic_id,
            20,
            15,
            30,
            "Need to improve calculation speed.",
            "2026-12-18"
        )

        self.assertIsInstance(attempt_id, int)

    def test_get_attempts(self):

        topic_id = db.add_aptitude_topic(
            "Logical Reasoning",
            "Blood Relations"
        )

        db.add_aptitude_attempt(
            topic_id,
            10,
            8,
            15,
            "Practised basic questions.",
            "2026-12-18"
        )

        attempts = db.get_aptitude_attempts()

        self.assertEqual(len(attempts), 1)
        self.assertEqual(
            attempts[0]["correct_answers"],
            8
        )

    def test_invalid_correct_answers(self):

        topic_id = db.add_aptitude_topic(
            "Verbal Ability",
            "Vocabulary"
        )

        with self.assertRaises(ValueError):

            db.add_aptitude_attempt(
                topic_id,
                10,
                12,
                20
            )

    def test_invalid_total_questions(self):

        topic_id = db.add_aptitude_topic(
            "Quantitative Aptitude",
            "Ratios"
        )

        with self.assertRaises(ValueError):

            db.add_aptitude_attempt(
                topic_id,
                0,
                0,
                10
            )

    def test_invalid_time(self):

        topic_id = db.add_aptitude_topic(
            "Logical Reasoning",
            "Puzzles"
        )

        with self.assertRaises(ValueError):

            db.add_aptitude_attempt(
                topic_id,
                10,
                8,
                0
            )

    def test_delete_topic_cascades_attempts(self):

        topic_id = db.add_aptitude_topic(
            "Verbal Ability",
            "Reading Comprehension"
        )

        db.add_aptitude_attempt(
            topic_id,
            10,
            7,
            20
        )

        deleted = db.delete_aptitude_topic(topic_id)

        self.assertTrue(deleted)
        self.assertEqual(
            len(db.get_aptitude_topics()),
            0
        )
        self.assertEqual(
            len(db.get_aptitude_attempts()),
            0
        )


if __name__ == "__main__":
    unittest.main()