
import pandas as pd


def prepare_trend_data(attempts):
    if not attempts:
        return pd.DataFrame()

    df = pd.DataFrame(attempts)

    required = {
        "attempted_at",
        "time_taken",
        "independent",
        "mistake"
    }

    if not required.issubset(df.columns):
        return pd.DataFrame()

    df = df.copy()

    df["attempted_at"] = pd.to_datetime(
        df["attempted_at"],
        errors="coerce"
    )

    df["time_taken"] = pd.to_numeric(
        df["time_taken"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["attempted_at", "time_taken"]
    )

    df = df[df["time_taken"] > 0]

    if "solved" not in df.columns:
        df["solved"] = None

    df["solved"] = pd.to_numeric(
        df["solved"],
        errors="coerce"
    )

    df["mistake_flag"] = (
        df["mistake"].fillna("None") != "None"
    ).astype(int)

    df["independent"] = pd.to_numeric(
        df["independent"],
        errors="coerce"
    ).fillna(0)

    return df.sort_values("attempted_at").reset_index(
        drop=True
    )


def get_weekly_performance_trends(attempts):
    df = prepare_trend_data(attempts)

    if df.empty:
        return pd.DataFrame()

    df["week"] = (
        df["attempted_at"]
        .dt.to_period("W")
        .astype(str)
    )

    results = []

    for week, group in df.groupby("week", sort=True):

        known = group.dropna(subset=["solved"])

        total = len(group)

        results.append({
            "week": week,
            "total_attempts": total,
            "independent_rate": round(
                group["independent"].mean() * 100, 2
            ),
            "average_time": round(
                group["time_taken"].mean(), 2
            ),
            "mistake_rate": round(
                group["mistake_flag"].mean() * 100, 2
            ),
            "known_outcomes": len(known),
            "success_rate": (
                round(known["solved"].mean() * 100, 2)
                if not known.empty else None
            )
        })

    return pd.DataFrame(results)


def get_performance_period_comparison(attempts):
    """
    Compare the latest 14-day period with the preceding
    14-day period, ending at the latest recorded attempt.

    This avoids comparing against dates on which no data
    has yet been recorded.
    """

    df = prepare_trend_data(attempts)

    if df.empty:
        return {
            "available": False,
            "current": {},
            "previous": {},
            "changes": {}
        }

    latest_date = df["attempted_at"].max()

    current_start = latest_date - pd.Timedelta(days=13)
    previous_start = latest_date - pd.Timedelta(days=27)
    previous_end = latest_date - pd.Timedelta(days=14)

    current = df[
        df["attempted_at"] >= current_start
    ]

    previous = df[
        (df["attempted_at"] >= previous_start)
        & (df["attempted_at"] < current_start)
    ]

    def summarize(group):

        if group.empty:
            return {
                "attempts": 0,
                "independent_rate": None,
                "success_rate": None,
                "average_time": None,
                "mistake_rate": None
            }

        known = group.dropna(subset=["solved"])

        return {
            "attempts": len(group),
            "independent_rate": round(
                group["independent"].mean() * 100, 2
            ),
            "success_rate": (
                round(known["solved"].mean() * 100, 2)
                if not known.empty else None
            ),
            "average_time": round(
                group["time_taken"].mean(), 2
            ),
            "mistake_rate": round(
                group["mistake_flag"].mean() * 100, 2
            )
        }

    current_stats = summarize(current)
    previous_stats = summarize(previous)

    changes = {}

    for metric in [
        "independent_rate",
        "success_rate",
        "average_time",
        "mistake_rate"
    ]:

        current_value = current_stats[metric]
        previous_value = previous_stats[metric]

        if (
            current_value is not None
            and previous_value is not None
        ):
            changes[metric] = round(
                current_value - previous_value, 2
            )
        else:
            changes[metric] = None

    return {
        "available": True,
        "current": current_stats,
        "previous": previous_stats,
        "changes": changes,
        "current_period_start": current_start.date().isoformat(),
        "current_period_end": latest_date.date().isoformat(),
        "previous_period_start": previous_start.date().isoformat(),
        "previous_period_end": previous_end.date().isoformat()
    }


def get_progress_trends(attempts):
    return {
        "weekly": get_weekly_performance_trends(attempts),
        "comparison": get_performance_period_comparison(
            attempts
        )
    }
