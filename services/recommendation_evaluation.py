
from datetime import date, timedelta

import pandas as pd

from services.mistake_patterns import classify_mistake


MIN_ATTEMPTS_PER_PERIOD = 3


def prepare_evaluation_data(attempts):

    if not attempts:
        return pd.DataFrame()

    df = pd.DataFrame(attempts).copy()

    required = {
        "topic",
        "mistake",
        "attempted_at"
    }

    if not required.issubset(df.columns):
        return pd.DataFrame()

    df["attempted_at"] = pd.to_datetime(
        df["attempted_at"],
        errors="coerce"
    )

    df = df.dropna(subset=["attempted_at"]).copy()

    if df.empty:
        return df

    df["pattern"] = df["mistake"].fillna("None").apply(
        classify_mistake
    )

    if "solved" not in df.columns:
        df["solved"] = None

    if "independent" not in df.columns:
        df["independent"] = 0

    df["solved"] = pd.to_numeric(
        df["solved"],
        errors="coerce"
    )

    df["independent"] = pd.to_numeric(
        df["independent"],
        errors="coerce"
    ).fillna(0)

    return df.reset_index(drop=True)


def calculate_period_metrics(
    attempts_df,
    pattern,
    topic
):
    """
    Calculate mistake and independent-solving rates
    for one experiment period.
    """

    if attempts_df.empty:

        return {
            "total_attempts": 0,
            "pattern_mistakes": 0,
            "mistake_rate": None,
            "known_outcomes": 0,
            "independent_attempts": 0,
            "independent_rate": None
        }

    df = attempts_df.copy()

    if topic != "All Topics":
        df = df[df["topic"] == topic]

    total_attempts = len(df)

    pattern_mistakes = int(
        (df["pattern"] == pattern).sum()
    )

    mistake_rate = (
        pattern_mistakes / total_attempts * 100
        if total_attempts else None
    )

    known = df[df["solved"].notna()]

    known_outcomes = len(known)

    independent_attempts = int(
        (known["independent"] == 1).sum()
    )

    independent_rate = (
        independent_attempts / known_outcomes * 100
        if known_outcomes else None
    )

    return {
        "total_attempts": total_attempts,
        "pattern_mistakes": pattern_mistakes,
        "mistake_rate": (
            round(mistake_rate, 2)
            if mistake_rate is not None else None
        ),
        "known_outcomes": known_outcomes,
        "independent_attempts": independent_attempts,
        "independent_rate": (
            round(independent_rate, 2)
            if independent_rate is not None else None
        )
    }


def evaluate_experiment(
    experiment,
    attempts,
    as_of=None
):
    """
    Compare a baseline period with a follow-up period.

    as_of is optional and makes evaluation deterministic
    in automated tests.
    """

    if as_of is None:
        as_of = date.today()

    elif isinstance(as_of, str):
        as_of = date.fromisoformat(as_of)

    elif isinstance(as_of, pd.Timestamp):
        as_of = as_of.date()

    start = date.fromisoformat(
        str(experiment["start_date"])[:10]
    )

    evaluation_days = int(
        experiment["evaluation_days"]
    )

    baseline_start = start - timedelta(days=14)
    baseline_end = start

    followup_start = start
    followup_end = start + timedelta(
        days=evaluation_days
    )

    df = prepare_evaluation_data(attempts)

    if df.empty:
        baseline_df = pd.DataFrame()
        followup_df = pd.DataFrame()

    else:

        dates = df["attempted_at"].dt.date

        baseline_mask = (
            (dates >= baseline_start)
            & (dates < baseline_end)
        )

        followup_mask = (
            (dates >= followup_start)
            & (dates < followup_end)
        )

        baseline_df = df[baseline_mask].copy()
        followup_df = df[followup_mask].copy()

    baseline = calculate_period_metrics(
        baseline_df,
        experiment["pattern"],
        experiment["topic"]
    )

    followup = calculate_period_metrics(
        followup_df,
        experiment["pattern"],
        experiment["topic"]
    )

    completed = as_of >= followup_end

    enough_baseline = (
        baseline["total_attempts"]
        >= MIN_ATTEMPTS_PER_PERIOD
    )

    enough_followup = (
        followup["total_attempts"]
        >= MIN_ATTEMPTS_PER_PERIOD
    )

    if not completed:

        status = "In Progress"

    elif not enough_baseline or not enough_followup:

        status = "Insufficient Data"

    else:

        status = "Evaluated"

    mistake_rate_change = None
    independent_rate_change = None

    if status == "Evaluated":

        if (
            baseline["mistake_rate"] is not None
            and followup["mistake_rate"] is not None
        ):

            mistake_rate_change = round(
                followup["mistake_rate"]
                - baseline["mistake_rate"],
                2
            )

        if (
            baseline["independent_rate"] is not None
            and followup["independent_rate"] is not None
        ):

            independent_rate_change = round(
                followup["independent_rate"]
                - baseline["independent_rate"],
                2
            )

    return {
        "experiment_id": experiment["id"],
        "pattern": experiment["pattern"],
        "topic": experiment["topic"],
        "recommendation": experiment["recommendation"],
        "start_date": start.isoformat(),
        "evaluation_end": followup_end.isoformat(),
        "status": status,
        "baseline": baseline,
        "followup": followup,
        "mistake_rate_change": mistake_rate_change,
        "independent_rate_change": independent_rate_change
    }


def evaluate_all_experiments(
    experiments,
    attempts,
    as_of=None
):

    return [
        evaluate_experiment(
            experiment,
            attempts,
            as_of=as_of
        )
        for experiment in experiments
    ]


def get_evaluation_summary(results):

    if not results:

        return {
            "total_experiments": 0,
            "evaluated": 0,
            "in_progress": 0,
            "insufficient_data": 0,
            "improved_mistake_rate": 0,
            "improved_independent_rate": 0
        }

    evaluated = [
        result
        for result in results
        if result["status"] == "Evaluated"
    ]

    return {
        "total_experiments": len(results),
        "evaluated": len(evaluated),
        "in_progress": sum(
            result["status"] == "In Progress"
            for result in results
        ),
        "insufficient_data": sum(
            result["status"] == "Insufficient Data"
            for result in results
        ),
        "improved_mistake_rate": sum(
            result["mistake_rate_change"] is not None
            and result["mistake_rate_change"] < 0
            for result in evaluated
        ),
        "improved_independent_rate": sum(
            result["independent_rate_change"] is not None
            and result["independent_rate_change"] > 0
            for result in evaluated
        )
    }
