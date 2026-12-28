
import pandas as pd


WEIGHTS = {
    "mistake_rate": 0.40,
    "assisted_rate": 0.35,
    "failure_rate": 0.25
}

MIN_ATTEMPTS = 3


def get_topic_weakness(attempts):
    """
    Calculate a weakness score for each topic.

    Components:
        Mistake rate: 40%
        Assisted rate: 35%
        Failure rate: 25%

    Missing components are excluded and the remaining
    weights are normalized.

    Topics with fewer than three attempts are not scored.
    """

    if not attempts:
        return pd.DataFrame()

    df = pd.DataFrame(attempts)

    if df.empty:
        return pd.DataFrame()

    results = []

    for topic, group in df.groupby("topic"):

        total_attempts = len(group)

        # 1. Mistake rate
        mistake_rate = (
            (group["mistake"] != "None").sum()
            / total_attempts
        ) * 100

        # 2. Assisted rate among successfully solved attempts
        solved_attempts = group[group["solved"] == 1]

        if len(solved_attempts) > 0:
            assisted_rate = (
                (solved_attempts["independent"] == 0).sum()
                / len(solved_attempts)
            ) * 100
        else:
            assisted_rate = None

        # 3. Failure rate using only known outcomes
        known_outcomes = group[group["solved"].notna()]

        known_count = len(known_outcomes)

        if known_count > 0:
            failure_rate = (
                (known_outcomes["solved"] == 0).sum()
                / known_count
            ) * 100
        else:
            failure_rate = None

        # Include only available components.
        components = {
            "mistake_rate": mistake_rate
        }

        if assisted_rate is not None:
            components["assisted_rate"] = assisted_rate

        if failure_rate is not None:
            components["failure_rate"] = failure_rate

        # Normalize weights when components are missing.
        available_weight = sum(
            WEIGHTS[name] for name in components
        )

        score = sum(
            value * WEIGHTS[name]
            for name, value in components.items()
        ) / available_weight

        # Classify only when sufficient data exists.
        if total_attempts < MIN_ATTEMPTS:
            score = None
            status = "Not enough data"
            priority = "Unclassified"

        elif score >= 70:
            status = "High weakness"
            priority = "High"

        elif score >= 40:
            status = "Moderate weakness"
            priority = "Medium"

        else:
            status = "Low weakness"
            priority = "Low"

        results.append({
            "topic": topic,
            "total_attempts": total_attempts,
            "known_outcomes": known_count,
            "mistake_rate": round(mistake_rate, 2),
            "assisted_rate": (
                round(assisted_rate, 2)
                if assisted_rate is not None else None
            ),
            "failure_rate": (
                round(failure_rate, 2)
                if failure_rate is not None else None
            ),
            "weakness_score": (
                round(score, 2)
                if score is not None else None
            ),
            "status": status,
            "priority": priority
        })

    result_df = pd.DataFrame(results)

    result_df["_sort_score"] = (
        result_df["weakness_score"].fillna(-1)
    )

    result_df = result_df.sort_values(
        by="_sort_score",
        ascending=False
    )

    result_df = result_df.drop(columns="_sort_score")

    return result_df.reset_index(drop=True)
