
import pandas as pd


# Each existing mistake category is mapped to an
# interpretable learning pattern.

MISTAKE_PATTERN_MAP = {
    "Couldn't identify approach": "Problem Decomposition",
    "Incorrect logic": "Logical Reasoning",
    "Missed edge case": "Edge Case Handling",
    "Time complexity too high": "Complexity Analysis",
    "Implementation error": "Implementation Accuracy",
    "Needed hints/editorial": "Independent Problem Solving",
    "Other": "Unclassified",
    "None": None
}


PATTERN_DESCRIPTIONS = {
    "Problem Decomposition": (
        "Difficulty identifying the algorithm or breaking "
        "a problem into manageable steps."
    ),
    "Logical Reasoning": (
        "Difficulty maintaining correct conditions, "
        "invariants or logical relationships."
    ),
    "Edge Case Handling": (
        "Important boundary conditions or unusual inputs "
        "are being overlooked."
    ),
    "Complexity Analysis": (
        "Difficulty selecting or implementing an approach "
        "that meets time-complexity constraints."
    ),
    "Implementation Accuracy": (
        "The intended approach is not being translated "
        "correctly into working code."
    ),
    "Independent Problem Solving": (
        "The problem often requires hints or editorial "
        "assistance before progress can be made."
    ),
    "Unclassified": (
        "The recorded mistake does not fit a specific "
        "available category."
    )
}


def classify_mistake(mistake):
    """
    Map a recorded mistake category to a learning pattern.

    This is a rule-based mapping, not an ML prediction.
    """

    if mistake is None:
        return None

    normalized = str(mistake).strip()

    return MISTAKE_PATTERN_MAP.get(
        normalized,
        "Unclassified"
    )

def prepare_mistake_data(attempts):
    """
    Prepare attempt history and assign learning patterns.

    Keep mistake-free attempts so that they are included
    in total-attempt denominators for rate calculations.
    """

    columns = [
        "id",
        "topic",
        "mistake",
        "attempted_at",
        "pattern"
    ]

    if not attempts:
        return pd.DataFrame(columns=columns)

    df = pd.DataFrame(attempts).copy()

    required = {"topic", "mistake"}

    if not required.issubset(df.columns):
        return pd.DataFrame(columns=columns)

    df["mistake"] = df["mistake"].fillna("None")

    df["pattern"] = df["mistake"].apply(
        classify_mistake
    )

    if "attempted_at" in df.columns:

        df["attempted_at"] = pd.to_datetime(
            df["attempted_at"],
            errors="coerce"
        )

    return df.reset_index(drop=True)



def get_pattern_statistics(attempts):
    """
    Calculate the frequency of each learning pattern.
    """

    df = prepare_mistake_data(attempts)

    if df.empty:
        return pd.DataFrame(columns=[
            "pattern",
            "occurrences",
            "affected_topics",
            "description"
        ])

    mistake_df = df[
        df["pattern"].isin(PATTERN_DESCRIPTIONS)
    ]

    if mistake_df.empty:
        return pd.DataFrame(columns=[
            "pattern",
            "occurrences",
            "affected_topics",
            "description"
        ])

    stats = (
        mistake_df.groupby("pattern")
        .agg(
            occurrences=("pattern", "count"),
            affected_topics=("topic", "nunique")
        )
        .reset_index()
    )

    stats["description"] = stats["pattern"].map(
        PATTERN_DESCRIPTIONS
    )

    return stats.sort_values(
        by="occurrences",
        ascending=False
    ).reset_index(drop=True)


def get_topic_pattern_statistics(attempts):
    """
    Identify which learning patterns appear in which topics.
    """

    df = prepare_mistake_data(attempts)

    if df.empty:
        return pd.DataFrame(columns=[
            "topic",
            "pattern",
            "occurrences"
        ])

    mistake_df = df[
        df["pattern"].isin(PATTERN_DESCRIPTIONS)
    ]

    if mistake_df.empty:
        return pd.DataFrame(columns=[
            "topic",
            "pattern",
            "occurrences"
        ])

    return (
        mistake_df.groupby(["topic", "pattern"])
        .size()
        .reset_index(name="occurrences")
        .sort_values(
            by="occurrences",
            ascending=False
        )
        .reset_index(drop=True)
    )


def get_mistake_pattern_summary(attempts):

    df = prepare_mistake_data(attempts)

    stats = get_pattern_statistics(attempts)

    if df.empty:

        return {
            "total_attempts": 0,
            "mistake_attempts": 0,
            "classified_patterns": 0,
            "unclassified_attempts": 0,
            "most_common_pattern": None,
            "pattern_statistics": stats
        }

    mistake_df = df[
        df["pattern"].isin(PATTERN_DESCRIPTIONS)
    ]

    if stats.empty:
        most_common = None
    else:
        most_common = stats.iloc[0]["pattern"]

    return {
        "total_attempts": len(df),
        "mistake_attempts": len(mistake_df),
        "classified_patterns": mistake_df["pattern"].nunique(),
        "unclassified_attempts": int(
            (df["pattern"] == "Unclassified").sum()
        ),
        "most_common_pattern": most_common,
        "pattern_statistics": stats
    }
