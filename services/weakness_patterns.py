
import pandas as pd

from services.mistake_patterns import (
    prepare_mistake_data,
    get_pattern_statistics
)


MIN_RECURRING_OCCURRENCES = 2
HIGH_PRIORITY_OCCURRENCES = 3


def get_recurring_patterns(attempts):

    stats = get_pattern_statistics(attempts)

    if stats.empty:
        return pd.DataFrame(columns=[
            "pattern",
            "occurrences",
            "affected_topics",
            "description",
            "priority",
            "status"
        ])

    results = stats.copy()

    def assign_priority(row):

        if row["occurrences"] >= HIGH_PRIORITY_OCCURRENCES:
            return "High"

        if row["occurrences"] >= MIN_RECURRING_OCCURRENCES:
            return "Medium"

        return "Low"

    results["priority"] = results.apply(
        assign_priority,
        axis=1
    )

    results["status"] = results["occurrences"].apply(
        lambda count: (
            "Recurring"
            if count >= MIN_RECURRING_OCCURRENCES
            else "Isolated"
        )
    )

    return results.sort_values(
        by=["occurrences", "affected_topics"],
        ascending=[False, False]
    ).reset_index(drop=True)


def get_pattern_topic_details(attempts):

    df = prepare_mistake_data(attempts)

    if df.empty:
        return pd.DataFrame(columns=[
            "pattern",
            "topic",
            "occurrences"
        ])

    df = df[df["pattern"] != "Unclassified"]

    if df.empty:
        return pd.DataFrame(columns=[
            "pattern",
            "topic",
            "occurrences"
        ])

    details = (
        df.groupby(["pattern", "topic"])
        .size()
        .reset_index(name="occurrences")
    )

    return details.sort_values(
        by="occurrences",
        ascending=False
    ).reset_index(drop=True)


def get_recurring_weakness_summary(attempts):

    recurring = get_recurring_patterns(attempts)

    if recurring.empty:

        return {
            "total_patterns": 0,
            "recurring_patterns": 0,
            "high_priority_patterns": 0,
            "most_common_pattern": None,
            "patterns": recurring,
            "topic_details": get_pattern_topic_details(attempts)
        }

    return {
        "total_patterns": len(recurring),
        "recurring_patterns": int(
            (recurring["status"] == "Recurring").sum()
        ),
        "high_priority_patterns": int(
            (recurring["priority"] == "High").sum()
        ),
        "most_common_pattern": recurring.iloc[0]["pattern"],
        "patterns": recurring,
        "topic_details": get_pattern_topic_details(attempts)
    }
