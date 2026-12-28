import pandas as pd


SUBJECTS = [
    "OS",
    "DBMS",
    "Computer Networks",
    "OOP"
]


def prepare_cs_data(topics):
    if not topics:
        return pd.DataFrame()

    df = pd.DataFrame(topics)

    required_columns = {
        "id",
        "subject",
        "topic",
        "status",
        "confidence"
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    return df


def get_cs_overall_statistics(topics):
    df = prepare_cs_data(topics)

    if df.empty:
        return {
            "total_topics": 0,
            "completed": 0,
            "in_progress": 0,
            "not_started": 0,
            "average_confidence": 0.0,
            "completion_rate": 0.0
        }

    total = len(df)

    completed = int(
        (df["status"] == "Completed").sum()
    )

    in_progress = int(
        (df["status"] == "In Progress").sum()
    )

    not_started = int(
        (df["status"] == "Not Started").sum()
    )

    return {
        "total_topics": total,
        "completed": completed,
        "in_progress": in_progress,
        "not_started": not_started,
        "average_confidence": round(
            float(df["confidence"].mean()), 2
        ),
        "completion_rate": round(
            completed / total * 100, 2
        )
    }


def get_subject_statistics(topics):
    df = prepare_cs_data(topics)

    if df.empty:
        return pd.DataFrame()

    results = []

    for subject in SUBJECTS:
        group = df[df["subject"] == subject]

        total = len(group)

        completed = int(
            (group["status"] == "Completed").sum()
        )

        in_progress = int(
            (group["status"] == "In Progress").sum()
        )

        not_started = int(
            (group["status"] == "Not Started").sum()
        )

        average_confidence = (
            float(group["confidence"].mean())
            if total > 0 else 0
        )

        completion_rate = (
            completed / total * 100
            if total > 0 else 0
        )

        results.append({
            "subject": subject,
            "total_topics": total,
            "completed": completed,
            "in_progress": in_progress,
            "not_started": not_started,
            "average_confidence": round(
                average_confidence, 2
            ),
            "completion_rate": round(
                completion_rate, 2
            )
        })

    return pd.DataFrame(results)


def get_topics_needing_attention(topics):
    df = prepare_cs_data(topics)

    if df.empty:
        return pd.DataFrame()

    attention = df[
        (df["status"] != "Completed")
        | (df["confidence"] <= 2)
    ].copy()

    if attention.empty:
        return pd.DataFrame()

    attention["priority"] = attention.apply(
        lambda row: (
            "High"
            if row["confidence"] <= 2
            else "Medium"
            if row["status"] == "In Progress"
            else "Low"
        ),
        axis=1
    )

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    attention["priority_order"] = (
        attention["priority"].map(priority_order)
    )

    attention = attention.sort_values(
        by=["priority_order", "confidence"]
    )

    return attention.drop(
        columns=["priority_order"]
    ).reset_index(drop=True)


def get_core_cs_insights(topics):
    return {
        "overall": get_cs_overall_statistics(topics),
        "subjects": get_subject_statistics(topics),
        "attention": get_topics_needing_attention(topics)
    }