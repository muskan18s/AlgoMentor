
import tempfile
import unittest

from datetime import date, timedelta
from pathlib import Path

import database.db as db

from services.revision import (
    get_next_interval,
    schedule_first_revision,
    finish_revision,
    get_revision_summary
)


class TestRevisionScheduler(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        db.DB_PATH = (
            Path(self.temp_dir.name) / "test_algomentor.db"
        )

        db.initialize_database()

        self.problem_id = db.add_problem(
            title="Two Sum",
            platform="LeetCode",
            topic="Arrays",
            difficulty="Easy",
            url="https://leetcode.com/problems/two-sum/"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    # ---------------------------------
    # Interval tests
    # ---------------------------------

    def test_independent_progression(self):

        self.assertEqual(
            get_next_interval(1, "independent"),
            3
        )

        self.assertEqual(
            get_next_interval(3, "independent"),
            7
        )

        self.assertEqual(
            get_next_interval(7, "independent"),
            14
        )

    def test_maximum_interval(self):

        self.assertEqual(
            get_next_interval(30, "independent"),
            30
        )

    def test_assisted_revision(self):

        self.assertEqual(
            get_next_interval(7, "assisted"),
            3
        )

    def test_unsolved_revision(self):

        self.assertEqual(
            get_next_interval(14, "not_solved"),
            1
        )

    def test_invalid_result(self):

        with self.assertRaises(ValueError):
            get_next_interval(1, "invalid")

    # ---------------------------------
    # Database and scheduling tests
    # ---------------------------------

    def test_first_revision_scheduling(self):

        task_id = schedule_first_revision(
            self.problem_id
        )

        self.assertIsNotNone(task_id)

        tasks = db.get_revision_tasks()

        self.assertEqual(len(tasks), 1)

        self.assertEqual(
            tasks[0]["interval_days"],
            1
        )

    def test_duplicate_pending_revision(self):

        schedule_first_revision(self.problem_id)

        second_task = schedule_first_revision(
            self.problem_id
        )

        self.assertIsNone(second_task)

        self.assertEqual(
            len(db.get_revision_tasks()),
            1
        )

    def test_complete_revision_and_reschedule(self):

        task_id = schedule_first_revision(
            self.problem_id
        )

        result = finish_revision(
            task_id,
            "independent"
        )

        self.assertEqual(
            result["next_interval"],
            3
        )

        tasks = db.get_revision_tasks()

        self.assertEqual(len(tasks), 2)

        completed = [
            task for task in tasks
            if task["status"] == "completed"
        ]

        pending = [
            task for task in tasks
            if task["status"] == "pending"
        ]

        self.assertEqual(len(completed), 1)
        self.assertEqual(len(pending), 1)

        self.assertEqual(
            pending[0]["interval_days"],
            3
        )

    def test_assisted_revision_resets_interval(self):

        task_id = db.add_revision_task(
            self.problem_id,
            date.today().isoformat(),
            7
        )

        result = finish_revision(
            task_id,
            "assisted"
        )

        self.assertEqual(
            result["next_interval"],
            3
        )

    def test_unsolved_revision_resets_to_one_day(self):

        task_id = db.add_revision_task(
            self.problem_id,
            date.today().isoformat(),
            14
        )

        result = finish_revision(
            task_id,
            "not_solved"
        )

        self.assertEqual(
            result["next_interval"],
            1
        )

    def test_revision_summary(self):

        db.add_revision_task(
            self.problem_id,
            (date.today() - timedelta(days=2)).isoformat(),
            1
        )

        db.add_revision_task(
            self.problem_id,
            date.today().isoformat(),
            1
        )

        db.add_revision_task(
            self.problem_id,
            (date.today() + timedelta(days=2)).isoformat(),
            3
        )

        summary = get_revision_summary()

        self.assertEqual(len(summary["overdue"]), 1)
        self.assertEqual(len(summary["today"]), 1)
        self.assertEqual(len(summary["upcoming"]), 1)


if __name__ == "__main__":
    unittest.main()
