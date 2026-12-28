
import unittest
import tempfile
import os
import sqlite3
from database import db


class TestInterviewDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        db.DB_PATH = os.path.join(
            self.temp_dir.name,
            "test_interview.db"
        )

        db.initialize_database()

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def create_question(self):
        return db.add_interview_question(
            "DSA",
            "",
            "Arrays",
            "Explain the Two Sum problem.",
            "Easy"
        )

    def create_session(self):
        return db.add_interview_session(
            "DSA",
            45,
            4,
            "Good practice session.",
            "2026-12-19"
        )

    def test_add_question(self):
        question_id = self.create_question()
        questions = db.get_interview_questions()

        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["id"], question_id)

    def test_filter_questions_by_category(self):
        self.create_question()

        db.add_interview_question(
            "Behavioural",
            "",
            "Teamwork",
            "Describe a challenging team experience.",
            "Not Applicable"
        )

        questions = db.get_interview_questions("DSA")

        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["category"], "DSA")

    def test_invalid_question_category(self):
        with self.assertRaises(ValueError):
            db.add_interview_question(
                "Invalid",
                "",
                "Arrays",
                "Test question",
                "Easy"
            )

    def test_empty_question_rejected(self):
        with self.assertRaises(ValueError):
            db.add_interview_question(
                "DSA",
                "",
                "Arrays",
                "",
                "Easy"
            )

    def test_delete_question(self):
        question_id = self.create_question()

        result = db.delete_interview_question(question_id)

        self.assertTrue(result)
        self.assertEqual(db.get_interview_questions(), [])

    def test_add_session(self):
        session_id = self.create_session()
        sessions = db.get_interview_sessions()

        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["id"], session_id)

    def test_invalid_session_rating(self):
        with self.assertRaises(ValueError):
            db.add_interview_session(
                "DSA", 45, 7
            )

    def test_add_response(self):
        question_id = self.create_question()
        session_id = self.create_session()

        response_id = db.add_interview_response(
            session_id,
            question_id,
            "Used a hash map.",
            4,
            "Strong"
        )

        responses = db.get_interview_responses(session_id)

        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0]["id"], response_id)
        self.assertEqual(responses[0]["outcome"], "Strong")
        self.assertEqual(responses[0]["needs_revisit"], 0)

    def test_response_needs_revisit(self):
        question_id = self.create_question()
        session_id = self.create_session()

        db.add_interview_response(
            session_id,
            question_id,
            "Could not explain the complexity.",
            2,
            "Needs Work"
        )

        responses = db.get_interview_responses()

        self.assertEqual(responses[0]["needs_revisit"], 1)

    def test_duplicate_question_in_session_rejected(self):
        question_id = self.create_question()
        session_id = self.create_session()

        db.add_interview_response(
            session_id,
            question_id,
            "First attempt",
            3,
            "Partial"
        )

        with self.assertRaises(sqlite3.IntegrityError):
            db.add_interview_response(
                session_id,
                question_id,
                "Second attempt",
                4,
                "Strong"
            )

    def test_session_question_count(self):
        question1 = self.create_question()

        question2 = db.add_interview_question(
            "Core CS",
            "OS",
            "Processes",
            "What is a process?",
            "Easy"
        )

        session_id = self.create_session()

        db.add_interview_response(
            session_id, question1, "Answer 1", 4, "Strong"
        )

        db.add_interview_response(
            session_id, question2, "Answer 2", 3, "Partial"
        )

        sessions = db.get_interview_sessions()

        self.assertEqual(
            sessions[0]["questions_attempted"], 2
        )


if __name__ == "__main__":
    unittest.main()
