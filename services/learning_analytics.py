import pandas as pd


def prepare_activity_data(attempts):
    """
    Convert recorded DSA attempts into a clean activity DataFrame.
    Invalid or missing timestamps are excluded.
    """

    if not attempts:
        return pd.DataFrame(
            columns=["attempted_at", "activity_date"]
        )

    df = pd.DataFrame(attempts)

    if "attempted_at" not in df.columns:
        return pd.DataFrame(
            columns=["attempted_at", "activity_date"]
        )

    df = df.copy()

    df["attempted_at"] = pd.to_datetime(
        df["attempted_at"],
        errors="coerce"
    )

    df = df.dropna(subset=["attempted_at"])

    df["activity_date"] = (
        df["attempted_at"].dt.date
    )

    return df.reset_index(drop=True)


def get_daily_activity(attempts):
    """
    Return the number of attempts recorded on each active day.
    """

    df = prepare_activity_data(attempts)

    if df.empty:
        return pd.DataFrame(
            columns=["activity_date", "attempts"]
        )

    daily = (
        df.groupby("activity_date")
        .size()
        .reset_index(name="attempts")
        .sort_values("activity_date")
        .reset_index(drop=True)
    )

    return daily


def get_weekly_activity(attempts):
    """
    Return the number of attempts recorded in each calendar week.
    Weeks run from Monday to Sunday.
    """

    df = prepare_activity_data(attempts)

    if df.empty:
        return pd.DataFrame(
            columns=["week", "attempts", "active_days"]
        )

    df["week"] = (
        df["attempted_at"]
        .dt.to_period("W")
        .astype(str)
    )

    weekly = (
        df.groupby("week")
        .agg(
            attempts=("week", "count"),
            active_days=("activity_date", "nunique")
        )
        .reset_index()
        .sort_values("week")
        .reset_index(drop=True)
    )

    return weekly


def get_longest_streak(daily_activity):
    """
    Calculate the longest sequence of consecutive active days.
    """

    if daily_activity.empty:
        return 0

    dates = sorted(
        daily_activity["activity_date"].tolist()
    )

    longest = 1
    current = 1

    for index in range(1, len(dates)):

        difference = (
            dates[index] - dates[index - 1]
        ).days

        if difference == 1:
            current += 1
        else:
            current = 1

        longest = max(longest, current)

    return longest


def get_current_recorded_streak(daily_activity):
    """
    Calculate the consecutive-day streak ending on the
    latest recorded activity date.
    """

    if daily_activity.empty:
        return 0

    dates = sorted(
        daily_activity["activity_date"].tolist(),
        reverse=True
    )

    streak = 1

    for index in range(1, len(dates)):

        difference = (
            dates[index - 1] - dates[index]
        ).days

        if difference == 1:
            streak += 1
        else:
            break

    return streak


def get_consistency_summary(attempts):
    """
    Calculate overall learning consistency statistics.
    """

    daily = get_daily_activity(attempts)

    if daily.empty:
        return {
            "total_attempts": 0,
            "active_days": 0,
            "average_attempts_per_active_day": 0,
            "most_active_day": None,
            "most_active_day_attempts": 0,
            "longest_streak": 0,
            "latest_recorded_streak": 0,
            "latest_activity_date": None
        }

    total_attempts = int(daily["attempts"].sum())

    active_days = len(daily)

    average_attempts = (
        total_attempts / active_days
    )

    most_active_index = daily["attempts"].idxmax()

    most_active_row = daily.loc[most_active_index]

    latest_date = daily["activity_date"].max()

    return {
        "total_attempts": total_attempts,
        "active_days": active_days,
        "average_attempts_per_active_day": round(
            average_attempts, 2
        ),
        "most_active_day": (
            most_active_row["activity_date"].isoformat()
        ),
        "most_active_day_attempts": int(
            most_active_row["attempts"]
        ),
        "longest_streak": get_longest_streak(daily),
        "latest_recorded_streak": (
            get_current_recorded_streak(daily)
        ),
        "latest_activity_date": latest_date.isoformat()
    }


def get_learning_consistency(attempts):
    """
    Return all learning consistency analytics together.
    """

    return {
        "summary": get_consistency_summary(attempts),
        "daily_activity": get_daily_activity(attempts),
        "weekly_activity": get_weekly_activity(attempts)
    }
