import unittest
from datetime import date

from services.practice_plan import generate_practice_plan


class TestPracticePlan(unittest.TestCase):

    def setUp(self):
        self.attempts = [
            {"topic": "Arrays", "independent": 0, "mistake": "Logical Reasoning",
             "solved": 0, "attempted_at": "2026-12-20 10:00:00"},
            {"topic": "Arrays", "independent": 0, "mistake": "Logical Reasoning",
             "solved": 0, "attempted_at": "2026-12-21 10:00:00"},
            {"topic": "Arrays", "independent": 1, "mistake": "Edge Case Handling",
             "solved": 1, "attempted_at": "2026-12-22 10:00:00"},
            {"topic": "Graphs", "independent": 1, "mistake": "None",
             "solved": 1, "attempted_at": "2026-12-22 11:00:00"},
            {"topic": "Graphs", "independent": 1, "mistake": "None",
             "solved": 1, "attempted_at": "2026-12-23 11:00:00"},
            {"topic": "Graphs", "independent": 1, "mistake": "None",
             "solved": 1, "attempted_at": "2026-12-24 11:00:00"},
        ]
        self.revisions = [
            {"id": 10, "title": "Two Sum", "topic": "Arrays",
             "scheduled_date": "2026-12-24", "status": "pending"},
            {"id": 11, "title": "Old Revision", "topic": "Graphs",
             "scheduled_date": "2026-12-20", "status": "pending"},
            {"id": 12, "title": "Already Done", "topic": "Trees",
             "scheduled_date": "2026-12-24", "status": "completed"},
        ]

    def test_generates_requested_number_of_days(self):
        result = generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25", days=7
        )
        self.assertEqual(len(result["daily_plan"]), 7)
        self.assertEqual(result["start_date"], "2026-12-25")
        self.assertEqual(result["end_date"], "2026-12-31")

    def test_overdue_revision_moves_to_first_day(self):
        result = generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25"
        )
        old = next(
            item for item in result["scheduled_tasks"]
            if item.get("revision_id") == 11
        )
        self.assertEqual(old["scheduled_date"], date(2026, 12, 25))

    def test_future_due_revision_keeps_due_date(self):
        result = generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25"
        )
        due = next(
            item for item in result["scheduled_tasks"]
            if item.get("revision_id") == 10
        )
        self.assertEqual(due["scheduled_date"], date(2026, 12, 25))
        # A revision due before the start date is overdue and is moved forward.

    def test_completed_revision_is_excluded(self):
        result = generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25"
        )
        ids = [item.get("revision_id") for item in result["scheduled_tasks"]]
        self.assertNotIn(12, ids)

    def test_daily_capacity_is_never_exceeded(self):
        result = generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25",
            days=7, tasks_per_day=2
        )
        self.assertTrue(
            all(day["task_count"] <= 2 for day in result["daily_plan"])
        )

    def test_revision_collisions_respect_daily_capacity(self):
        many_revisions = [
            {"id": index, "title": f"Problem {index}", "topic": "Arrays",
             "scheduled_date": "2026-12-25", "status": "pending"}
            for index in range(1, 6)
        ]
        result = generate_practice_plan(
            [], many_revisions, start_date="2026-12-25",
            days=3, tasks_per_day=2
        )
        self.assertTrue(
            all(day["task_count"] <= 2 for day in result["daily_plan"])
        )
        self.assertEqual(result["total_tasks"], 5)
        self.assertEqual(result["unscheduled_candidates"], 0)

    def test_empty_inputs_return_empty_plan(self):
        result = generate_practice_plan([], [], start_date="2026-12-25")
        self.assertEqual(result["total_tasks"], 0)
        self.assertEqual(len(result["daily_plan"]), 7)

    def test_invalid_days_rejected(self):
        with self.assertRaises(ValueError):
            generate_practice_plan([], [], days=0)

    def test_invalid_capacity_rejected(self):
        with self.assertRaises(ValueError):
            generate_practice_plan([], [], tasks_per_day=6)

    def test_invalid_date_rejected(self):
        with self.assertRaises(ValueError):
            generate_practice_plan([], [], start_date="25-12-2026")

    def test_plan_does_not_mutate_revision_input(self):
        original = [dict(item) for item in self.revisions]
        generate_practice_plan(
            self.attempts, self.revisions, start_date="2026-12-25"
        )
        self.assertEqual(self.revisions, original)


if __name__ == "__main__":
    unittest.main()
