import pandas as pd


SECTIONS = [
    "Quantitative Aptitude",
    "Logical Reasoning",
    "Verbal Ability"
]


def prepare_aptitude_data(attempts):

    if not attempts:
        return pd.DataFrame()

    df = pd.DataFrame(attempts)

    required_columns = {
        "id",
        "topic_id",
        "section",
        "topic",
        "total_questions",
        "correct_answers",
        "time_taken"
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    df = df.copy()

    df["accuracy"] = (
        df["correct_answers"]
        / df["total_questions"]
        * 100
    )

    df["incorrect_answers"] = (
        df["total_questions"]
        - df["correct_answers"]
    )

    df["average_time_per_question"] = (
        df["time_taken"]
        / df["total_questions"]
    )

    return df


def get_overall_aptitude_statistics(attempts):

    df = prepare_aptitude_data(attempts)

    if df.empty:
        return {
            "total_sessions": 0,
            "total_questions": 0,
            "correct_answers": 0,
            "incorrect_answers": 0,
            "accuracy": 0.0,
            "average_time_per_question": 0.0,
            "topics_practised": 0
        }

    total_questions = int(
        df["total_questions"].sum()
    )

    correct_answers = int(
        df["correct_answers"].sum()
    )

    incorrect_answers = (
        total_questions - correct_answers
    )

    total_time = float(df["time_taken"].sum())

    accuracy = (
        correct_answers / total_questions * 100
    )

    average_time = (
        total_time / total_questions
    )

    return {
        "total_sessions": len(df),
        "total_questions": total_questions,
        "correct_answers": correct_answers,
        "incorrect_answers": incorrect_answers,
        "accuracy": round(accuracy, 2),
        "average_time_per_question": round(
            average_time, 2
        ),
        "topics_practised": int(
            df["topic_id"].nunique()
        )
    }


def get_section_statistics(attempts):

    df = prepare_aptitude_data(attempts)

    if df.empty:
        return pd.DataFrame()

    results = []

    for section in SECTIONS:

        group = df[df["section"] == section]

        total_questions = int(
            group["total_questions"].sum()
        )

        correct_answers = int(
            group["correct_answers"].sum()
        )

        total_time = float(
            group["time_taken"].sum()
        )

        if total_questions == 0:
            accuracy = 0
            average_time = 0
        else:
            accuracy = (
                correct_answers / total_questions * 100
            )

            average_time = (
                total_time / total_questions
            )

        results.append({
            "section": section,
            "sessions": len(group),
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "accuracy": round(accuracy, 2),
            "average_time_per_question": round(
                average_time, 2
            )
        })

    return pd.DataFrame(results)


def get_topic_statistics(attempts):

    df = prepare_aptitude_data(attempts)

    if df.empty:
        return pd.DataFrame()

    results = []

    for (section, topic), group in df.groupby(
        ["section", "topic"]
    ):

        total_questions = int(
            group["total_questions"].sum()
        )

        correct_answers = int(
            group["correct_answers"].sum()
        )

        total_time = float(
            group["time_taken"].sum()
        )

        accuracy = (
            correct_answers / total_questions * 100
        )

        average_time = (
            total_time / total_questions
        )

        results.append({
            "section": section,
            "topic": topic,
            "sessions": len(group),
            "total_questions": total_questions,
            "correct_answers": correct_answers,
            "accuracy": round(accuracy, 2),
            "average_time_per_question": round(
                average_time, 2
            )
        })

    return (
        pd.DataFrame(results)
        .sort_values(
            by=["accuracy", "total_questions"],
            ascending=[True, False]
        )
        .reset_index(drop=True)
    )


def get_topics_needing_attention(attempts):

    topic_stats = get_topic_statistics(attempts)

    if topic_stats.empty:
        return pd.DataFrame()

    attention = topic_stats[
        topic_stats["accuracy"] < 70
    ].copy()

    if attention.empty:
        return pd.DataFrame()

    def assign_priority(accuracy):

        if accuracy < 40:
            return "High"

        if accuracy < 60:
            return "Medium"

        return "Low"

    attention["priority"] = (
        attention["accuracy"].apply(assign_priority)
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
        by=["priority_order", "accuracy"]
    )

    return attention.drop(
        columns=["priority_order"]
    ).reset_index(drop=True)


def get_aptitude_insights(attempts):

    return {
        "overall": get_overall_aptitude_statistics(
            attempts
        ),
        "sections": get_section_statistics(
            attempts
        ),
        "topics": get_topic_statistics(
            attempts
        ),
        "attention": get_topics_needing_attention(
            attempts
        )
    }