
import unittest
import pandas as pd

from services.recommendation_evaluation import (
    prepare_evaluation_data,
    calculate_period_metrics,
    evaluate_experiment,
    evaluate_all_experiments,
    get_evaluation_summary
)


class TestRecommendationEvaluation(unittest.TestCase):

    def setUp(self):

        self.experiment = {
            "id": 1,
            "pattern": "Edge Case Handling",
            "topic": "Arrays",
            "recommendation": "Practise boundary conditions.",
            "start_date": "2025-01-15",
            "evaluation_days": 14
        }

        self.attempts = []

        # Baseline: January 1-14
        # Four attempts, two edge-case mistakes,
        # two independently solved attempts.

        for day in range(1, 5):

            self.attempts.append({
                "id": day,
                "topic": "Arrays",
                "mistake": (
                    "Missed edge case"
                    if day <= 2
                    else "None"
                ),
                "attempted_at": (
                    f"2025-01-{day:02d} 10:00:00"
                ),
                "solved": 1,
                "independent": 1 if day <= 2 else 0
            })

        # Follow-up: January 15-28
        # Four attempts, one edge-case mistake,
        # three independently solved attempts.

        for day in range(15, 19):

            self.attempts.append({
                "id": day,
                "topic": "Arrays",
                "mistake": (
                    "Missed edge case"
                    if day == 15
                    else "None"
                ),
                "attempted_at": (
                    f"2025-01-{day:02d} 10:00:00"
                ),
                "solved": 1,
                "independent": 1 if day <= 17 else 0
            })

    def test_prepare_evaluation_data(self):

        df = prepare_evaluation_data(
            self.attempts
        )

        self.assertEqual(len(df), 8)

        self.assertIn("pattern", df.columns)

        self.assertIn("solved", df.columns)

    def test_empty_evaluation_data(self):

        df = prepare_evaluation_data([])

        self.assertTrue(df.empty)

    def test_period_metrics(self):

        df = prepare_evaluation_data(
            self.attempts
        )

        baseline = df[
            df["attempted_at"].dt.day <= 14
        ]

        result = calculate_period_metrics(
            baseline,
            "Edge Case Handling",
            "Arrays"
        )

        self.assertEqual(
            result["total_attempts"], 4
        )

        self.assertEqual(
            result["pattern_mistakes"], 2
        )

        self.assertEqual(
            result["mistake_rate"], 50.0
        )

        self.assertEqual(
            result["independent_rate"], 50.0
        )

    def test_topic_filtering(self):

        df = prepare_evaluation_data(
            self.attempts
        )

        extra = pd.DataFrame([{
            "id": 20,
            "topic": "Trees",
            "mistake": "Missed edge case",
            "attempted_at": pd.Timestamp(
                "2025-01-16 10:00:00"
            ),
            "pattern": "Edge Case Handling",
            "solved": 1,
            "independent": 1
        }])

        df = pd.concat(
            [df, extra],
            ignore_index=True
        )

        result = calculate_period_metrics(
            df,
            "Edge Case Handling",
            "Arrays"
        )

        self.assertEqual(
            result["total_attempts"], 8
        )

    def test_successful_evaluation(self):

        result = evaluate_experiment(
            self.experiment,
            self.attempts,
            as_of="2025-01-29"
        )

        self.assertEqual(
            result["status"], "Evaluated"
        )

        self.assertEqual(
            result["baseline"]["mistake_rate"],
            50.0
        )

        self.assertEqual(
            result["followup"]["mistake_rate"],
            25.0
        )

        self.assertEqual(
            result["mistake_rate_change"],
            -25.0
        )

        self.assertEqual(
            result["baseline"]["independent_rate"],
            50.0
        )

        self.assertEqual(
            result["followup"]["independent_rate"],
            75.0
        )

        self.assertEqual(
            result["independent_rate_change"],
            25.0
        )

    def test_experiment_in_progress(self):

        result = evaluate_experiment(
            self.experiment,
            self.attempts,
            as_of="2025-01-20"
        )

        self.assertEqual(
            result["status"], "In Progress"
        )

        self.assertIsNone(
            result["mistake_rate_change"]
        )

    def test_insufficient_followup_data(self):

        result = evaluate_experiment(
            self.experiment,
            self.attempts[:4],
            as_of="2025-01-29"
        )

        self.assertEqual(
            result["status"], "Insufficient Data"
        )

    def test_insufficient_baseline_data(self):

        result = evaluate_experiment(
            self.experiment,
            self.attempts[4:],
            as_of="2025-01-29"
        )

        self.assertEqual(
            result["status"], "Insufficient Data"
        )

    def test_unknown_solved_outcomes(self):

        attempts = []

        for index, original in enumerate(
            self.attempts
        ):

            item = original.copy()
            item["solved"] = None
            item["independent"] = 0

            attempts.append(item)

        result = evaluate_experiment(
            self.experiment,
            attempts,
            as_of="2025-01-29"
        )

        self.assertEqual(
            result["status"], "Evaluated"
        )

        self.assertIsNone(
            result["baseline"]["independent_rate"]
        )

        self.assertIsNone(
            result["independent_rate_change"]
        )

    def test_all_topics_scope(self):

        experiment = self.experiment.copy()
        experiment["topic"] = "All Topics"

        result = evaluate_experiment(
            experiment,
            self.attempts,
            as_of="2025-01-29"
        )

        self.assertEqual(
            result["status"], "Evaluated"
        )

    def test_evaluate_all_experiments(self):

        second = self.experiment.copy()
        second["id"] = 2
        second["pattern"] = "Logical Reasoning"

        results = evaluate_all_experiments(
            [self.experiment, second],
            self.attempts,
            as_of="2025-01-29"
        )

        self.assertEqual(len(results), 2)

    def test_evaluation_summary(self):

        results = [
            evaluate_experiment(
                self.experiment,
                self.attempts,
                as_of="2025-01-29"
            )
        ]

        summary = get_evaluation_summary(
            results
        )

        self.assertEqual(
            summary["total_experiments"], 1
        )

        self.assertEqual(
            summary["evaluated"], 1
        )

        self.assertEqual(
            summary["improved_mistake_rate"], 1
        )

        self.assertEqual(
            summary["improved_independent_rate"], 1
        )

    def test_empty_summary(self):

        result = get_evaluation_summary([])

        self.assertEqual(
            result["total_experiments"], 0
        )

        self.assertEqual(
            result["evaluated"], 0
        )


if __name__ == "__main__":
    unittest.main()
