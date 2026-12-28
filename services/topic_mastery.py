
import pandas as pd


MIN_ATTEMPTS = 3


def prepare_mastery_data(attempts):

    if not attempts:
        return pd.DataFrame()

    df = pd.DataFrame(attempts)

    required = {
        "topic",
        "independent",
        "mistake"
    }

    if not required.issubset(df.columns):
        return pd.DataFrame()

    df = df.copy()

    df = df.dropna(subset=["topic"])

    df["topic"] = df["topic"].astype(str).str.strip()

    df = df[df["topic"] != ""]

    df["independent"] = pd.to_numeric(
        df["independent"],
        errors="coerce"
    ).fillna(0)

    if "solved" not in df.columns:
        df["solved"] = None

    df["solved"] = pd.to_numeric(
        df["solved"],
        errors="coerce"
    )

    df["mistake_flag"] = (
        df["mistake"].fillna("None") != "None"
    ).astype(int)

    return df


def get_mastery_status(score, total_attempts):

    if total_attempts < MIN_ATTEMPTS:
        return "Not Enough Data"

    if score is None:
        return "Not Enough Data"

    if score >= 80:
        return "Mastered"

    if score >= 60:
        return "Developing"

    return "Needs Practice"


def calculate_topic_mastery(attempts):

    df = prepare_mastery_data(attempts)

    if df.empty:
        return pd.DataFrame(columns=[
            "topic",
            "total_attempts",
            "known_outcomes",
            "independent_rate",
            "success_rate",
            "mistake_free_rate",
            "mastery_score",
            "status"
        ])

    results = []

    for topic, group in df.groupby("topic"):

        total = len(group)

        independent_rate = (
            group["independent"].mean() * 100
        )

        known = group.dropna(subset=["solved"])

        success_rate = (
            known["solved"].mean() * 100
            if not known.empty else None
        )

        mistake_free_rate = (
            (1 - group["mistake_flag"].mean()) * 100
        )

        components = [
            (independent_rate, 0.40),
            (success_rate, 0.40),
            (mistake_free_rate, 0.20)
        ]

        available = [
            (score, weight)
            for score, weight in components
            if score is not None
        ]

        if total < MIN_ATTEMPTS or not available:

            mastery_score = None

        else:

            total_weight = sum(
                weight for _, weight in available
            )

            mastery_score = round(
                sum(
                    score * weight
                    for score, weight in available
                ) / total_weight,
                2
            )

        results.append({
            "topic": topic,
            "total_attempts": total,
            "known_outcomes": len(known),
            "independent_rate": round(
                independent_rate, 2
            ),
            "success_rate": (
                round(success_rate, 2)
                if success_rate is not None else None
            ),
            "mistake_free_rate": round(
                mistake_free_rate, 2
            ),
            "mastery_score": mastery_score,
            "status": get_mastery_status(
                mastery_score, total
            )
        })

    return (
        pd.DataFrame(results)
        .sort_values(
            by=["mastery_score", "total_attempts"],
            ascending=[True, False],
            na_position="last"
        )
        .reset_index(drop=True)
    )


def get_topic_mastery_summary(attempts):

    mastery = calculate_topic_mastery(attempts)

    if mastery.empty:

        return {
            "total_topics": 0,
            "mastered_topics": 0,
            "developing_topics": 0,
            "needs_practice": 0,
            "insufficient_data": 0,
            "average_mastery": None,
            "topics": mastery
        }

    scores = mastery.dropna(
        subset=["mastery_score"]
    )

    return {
        "total_topics": len(mastery),
        "mastered_topics": int(
            (mastery["status"] == "Mastered").sum()
        ),
        "developing_topics": int(
            (mastery["status"] == "Developing").sum()
        ),
        "needs_practice": int(
            (mastery["status"] == "Needs Practice").sum()
        ),
        "insufficient_data": int(
            (mastery["status"] == "Not Enough Data").sum()
        ),
        "average_mastery": (
            round(scores["mastery_score"].mean(), 2)
            if not scores.empty else None
        ),
        "topics": mastery
    }
