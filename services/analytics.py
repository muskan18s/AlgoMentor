
import pandas as pd


def prepare_data(attempts):
    """Convert database records into a Pandas DataFrame."""

    if not attempts:
        return pd.DataFrame()

    return pd.DataFrame(attempts)


def get_overall_statistics(attempts, problems):
    """Calculate overall performance metrics."""

    total_problems = len(problems)
    total_attempts = len(attempts)

    independent_attempts = sum(
        a["independent"] for a in attempts
    )

    independent_rate = (
        independent_attempts / total_attempts * 100
        if total_attempts > 0 else 0
    )

    average_time = (
        sum(a["time_taken"] for a in attempts) / total_attempts
        if total_attempts > 0 else 0
    )

    return {
        "total_problems": total_problems,
        "total_attempts": total_attempts,
        "independent_attempts": independent_attempts,
        "independent_rate": independent_rate,
        "average_time": average_time
    }


def get_topic_statistics(attempts):
    """Calculate performance for each DSA topic."""

    df = prepare_data(attempts)

    if df.empty:
        return pd.DataFrame()

    topic_stats = (
        df.groupby("topic")
        .agg(
            total_attempts=("id", "count"),
            unique_problems=("title", "nunique"),
            average_time=("time_taken", "mean"),
            independent_attempts=("independent", "sum")
        )
        .reset_index()
    )

    topic_stats["independent_rate"] = (
        topic_stats["independent_attempts"]
        / topic_stats["total_attempts"] * 100
    )

    mistake_df = df[df["mistake"] != "None"]

    mistake_counts = (
        mistake_df.groupby("topic")
        .size()
        .reset_index(name="mistake_count")
    )

    topic_stats = topic_stats.merge(
        mistake_counts,
        on="topic",
        how="left"
    )

    topic_stats["mistake_count"] = (
        topic_stats["mistake_count"]
        .fillna(0)
        .astype(int)
    )

    return topic_stats.sort_values(
        by="total_attempts",
        ascending=False
    )


def get_difficulty_statistics(attempts):
    """Analyze attempts by problem difficulty."""

    df = prepare_data(attempts)

    if df.empty:
        return pd.DataFrame()

    difficulty_stats = (
        df.groupby("difficulty")
        .agg(
            total_attempts=("id", "count"),
            average_time=("time_taken", "mean"),
            independent_attempts=("independent", "sum")
        )
        .reset_index()
    )

    difficulty_stats["independent_rate"] = (
        difficulty_stats["independent_attempts"]
        / difficulty_stats["total_attempts"] * 100
    )

    return difficulty_stats


def get_mistake_statistics(attempts):
    """Count the frequency of each mistake category."""

    df = prepare_data(attempts)

    if df.empty:
        return pd.DataFrame()

    mistake_df = df[df["mistake"] != "None"]

    if mistake_df.empty:
        return pd.DataFrame()

    return (
        mistake_df.groupby("mistake")
        .size()
        .reset_index(name="count")
        .sort_values(by="count", ascending=False)
    )


def get_independent_statistics(attempts):
    """Compare independent and assisted attempts."""

    df = prepare_data(attempts)

    if df.empty:
        return pd.DataFrame()

    attempt_types = df["independent"].map({
        1: "Independent",
        0: "Needed Help"
    })

    return (
        attempt_types.value_counts()
        .rename_axis("attempt_type")
        .reset_index(name="count")
    )
