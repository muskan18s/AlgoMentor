
import pandas as pd


CATEGORIES = ["DSA", "Core CS", "Behavioural"]


def prepare_interview_data(responses):
    if not responses:
        return pd.DataFrame()

    df = pd.DataFrame(responses)

    required_columns = {
        "id",
        "question_id",
        "category",
        "topic",
        "question",
        "self_rating",
        "outcome",
        "needs_revisit"
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    return df.copy()


def get_overall_interview_statistics(responses, sessions):
    df = prepare_interview_data(responses)

    total_sessions = len(sessions)
    average_session_rating = (
        sum(session["overall_rating"] for session in sessions)
        / total_sessions
        if total_sessions else 0
    )

    if df.empty:
        return {
            "total_sessions": total_sessions,
            "total_questions": 0,
            "unique_questions": 0,
            "average_session_rating": round(
                average_session_rating, 2
            ),
            "average_answer_rating": 0.0,
            "strong_answers": 0,
            "partial_answers": 0,
            "needs_work_answers": 0,
            "revisit_questions": 0
        }

    return {
        "total_sessions": total_sessions,
        "total_questions": len(df),
        "unique_questions": int(df["question_id"].nunique()),
        "average_session_rating": round(
            average_session_rating, 2
        ),
        "average_answer_rating": round(
            float(df["self_rating"].mean()), 2
        ),
        "strong_answers": int(
            (df["outcome"] == "Strong").sum()
        ),
        "partial_answers": int(
            (df["outcome"] == "Partial").sum()
        ),
        "needs_work_answers": int(
            (df["outcome"] == "Needs Work").sum()
        ),
        "revisit_questions": int(
            (df["needs_revisit"] == 1).sum()
        )
    }

def get_category_statistics(responses):
    df = prepare_interview_data(responses)

    if df.empty:
        return pd.DataFrame()

    results = []

    for category in CATEGORIES:
        group = df[df["category"] == category]

        total = len(group)

        results.append({
            "category": category,
            "total_attempts": total,
            "average_rating": round(
                float(group["self_rating"].mean()), 2
            ),
            "strong": int(
                (group["outcome"] == "Strong").sum()
            ),
            "partial": int(
                (group["outcome"] == "Partial").sum()
            ),
            "needs_work": int(
                (group["outcome"] == "Needs Work").sum()
            ),
            "revisit_count": int(
                (group["needs_revisit"] == 1).sum()
            )
        })

    return pd.DataFrame(results)



def get_question_statistics(responses):
    df = prepare_interview_data(responses)

    if df.empty:
        return pd.DataFrame()

    results = []

    for question_id, group in df.groupby("question_id"):
        if "created_at" in group.columns:
            group = group.sort_values(
                by=["created_at", "id"]
            )
        else:
            group = group.sort_values(by="id")

        latest = group.iloc[-1]

        results.append({
            "question_id": question_id,
            "question": latest["question"],
            "category": latest["category"],
            "topic": latest["topic"],
            "total_attempts": len(group),
            "average_rating": round(
                float(group["self_rating"].mean()), 2
            ),
            "strong": int(
                (group["outcome"] == "Strong").sum()
            ),
            "partial": int(
                (group["outcome"] == "Partial").sum()
            ),
            "needs_work": int(
                (group["outcome"] == "Needs Work").sum()
            ),
            "latest_outcome": latest["outcome"],
            "needs_revisit": int(latest["needs_revisit"])
        })

    return (
        pd.DataFrame(results)
        .sort_values(
            by=["average_rating", "total_attempts"],
            ascending=[True, False]
        )
        .reset_index(drop=True)
    )


def get_questions_to_revisit(responses):
    question_df = get_question_statistics(responses)

    if question_df.empty:
        return pd.DataFrame()

    revisit_df = question_df[
        question_df["needs_revisit"] == 1
    ].copy()

    return revisit_df.reset_index(drop=True)


def get_interview_insights(responses, sessions):
    return {
        "overall": get_overall_interview_statistics(
            responses, sessions
        ),
        "categories": get_category_statistics(responses),
        "questions": get_question_statistics(responses),
        "revisit": get_questions_to_revisit(responses)
    }
