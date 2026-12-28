
import pandas as pd

from services.mistake_patterns import (
    prepare_mistake_data,
    PATTERN_DESCRIPTIONS
)


def get_weekly_pattern_trends(attempts):

    df = prepare_mistake_data(attempts)

    if df.empty:
        return pd.DataFrame()

    if "attempted_at" not in df.columns:
        return pd.DataFrame()

    df = df.dropna(subset=["attempted_at"]).copy()

    if df.empty:
        return pd.DataFrame()

    df["week"] = (
        df["attempted_at"]
        .dt.to_period("W")
        .astype(str)
    )

    df["has_mistake"] = (
        df["pattern"].notna()
        & (df["pattern"] != "Unclassified")
    ).astype(int)

    rows = []

    for week, group in df.groupby("week", sort=True):

        total_attempts = len(group)

        for pattern in PATTERN_DESCRIPTIONS:

            count = int(
                (group["pattern"] == pattern).sum()
            )

            rows.append({
                "week": week,
                "pattern": pattern,
                "occurrences": count,
                "total_attempts": total_attempts,
                "error_rate": round(
                    count / total_attempts * 100, 2
                )
            })

    return pd.DataFrame(rows)


def compare_pattern_periods(attempts):

    df = prepare_mistake_data(attempts)

    if df.empty or "attempted_at" not in df.columns:

        return {
            "available": False,
            "patterns": pd.DataFrame()
        }

    df = df.dropna(subset=["attempted_at"]).copy()

    if df.empty:
        return {
            "available": False,
            "patterns": pd.DataFrame()
        }

    latest_date = df["attempted_at"].max()

    current_start = latest_date - pd.Timedelta(days=13)
    previous_start = latest_date - pd.Timedelta(days=27)

    current = df[
        df["attempted_at"] >= current_start
    ]

    previous = df[
        (df["attempted_at"] >= previous_start)
        & (df["attempted_at"] < current_start)
    ]

    if previous.empty:

        return {
            "available": False,
            "patterns": pd.DataFrame()
        }

    rows = []

    for pattern in PATTERN_DESCRIPTIONS:

        current_count = int(
            (current["pattern"] == pattern).sum()
        )

        previous_count = int(
            (previous["pattern"] == pattern).sum()
        )

        current_rate = (
            current_count / len(current) * 100
            if not current.empty else 0
        )

        previous_rate = (
            previous_count / len(previous) * 100
        )

        change = current_rate - previous_rate

        if change < -0.01:
            status = "Improving"

        elif change > 0.01:
            status = "Increasing"

        else:
            status = "Stable"

        rows.append({
            "pattern": pattern,
            "previous_attempts": len(previous),
            "current_attempts": len(current),
            "previous_occurrences": previous_count,
            "current_occurrences": current_count,
            "previous_rate": round(previous_rate, 2),
            "current_rate": round(current_rate, 2),
            "change": round(change, 2),
            "status": status
        })

    return {
        "available": True,
        "previous_period_start": previous_start.date().isoformat(),
        "previous_period_end": (
            (current_start - pd.Timedelta(days=1))
            .date().isoformat()
        ),
        "current_period_start": current_start.date().isoformat(),
        "current_period_end": latest_date.date().isoformat(),
        "patterns": pd.DataFrame(rows)
    }


def get_pattern_trend_insights(attempts):

    return {
        "weekly": get_weekly_pattern_trends(attempts),
        "comparison": compare_pattern_periods(attempts)
    }
