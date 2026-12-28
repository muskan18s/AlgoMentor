
import pandas as pd


MIN_REVISIONS = 2


def prepare_revision_data(tasks):
    """
    Convert revision task records into a DataFrame.
    Only completed revisions with a recorded result
    are used for performance analysis.
    """

    if not tasks:
        return pd.DataFrame()

    df = pd.DataFrame(tasks)

    if df.empty:
        return pd.DataFrame()

    required_columns = {
        "id",
        "problem_id",
        "title",
        "topic",
        "status",
        "result",
        "interval_days"
    }

    if not required_columns.issubset(df.columns):
        return pd.DataFrame()

    completed = df[
        (df["status"] == "completed")
        & (df["result"].notna())
    ].copy()

    return completed


def get_overall_revision_statistics(tasks):
    """
    Calculate overall revision performance.
    """

    df = prepare_revision_data(tasks)

    if df.empty:
        return {
            "total_revisions": 0,
            "independent": 0,
            "assisted": 0,
            "not_solved": 0,
            "success_rate": 0.0,
            "independent_rate": 0.0,
            "unique_problems": 0
        }

    total = len(df)

    independent = int(
        (df["result"] == "independent").sum()
    )

    assisted = int(
        (df["result"] == "assisted").sum()
    )

    not_solved = int(
        (df["result"] == "not_solved").sum()
    )

    successful = independent + assisted

    return {
        "total_revisions": total,
        "independent": independent,
        "assisted": assisted,
        "not_solved": not_solved,
        "success_rate": round(
            successful / total * 100, 2
        ),
        "independent_rate": round(
            independent / total * 100, 2
        ),
        "unique_problems": int(
            df["problem_id"].nunique()
        )
    }


def get_topic_revision_statistics(tasks):
    """
    Calculate revision performance topic by topic.

    Topics with fewer than MIN_REVISIONS are
    marked as having insufficient data.
    """

    df = prepare_revision_data(tasks)

    if df.empty:
        return pd.DataFrame()

    results = []

    for topic, group in df.groupby("topic"):

        total = len(group)

        independent = int(
            (group["result"] == "independent").sum()
        )

        assisted = int(
            (group["result"] == "assisted").sum()
        )

        not_solved = int(
            (group["result"] == "not_solved").sum()
        )

        successful = independent + assisted

        success_rate = successful / total * 100

        independent_rate = independent / total * 100

        if total < MIN_REVISIONS:
            status = "Not enough data"

        elif success_rate >= 80 and independent_rate >= 60:
            status = "Strong"

        elif not_solved / total >= 0.5:
            status = "Needs attention"

        else:
            status = "Improving"

        results.append({
            "topic": topic,
            "total_revisions": total,
            "independent": independent,
            "assisted": assisted,
            "not_solved": not_solved,
            "success_rate": round(success_rate, 2),
            "independent_rate": round(independent_rate, 2),
            "status": status
        })

    return (
        pd.DataFrame(results)
        .sort_values(
            by=["success_rate", "total_revisions"],
            ascending=[True, False]
        )
        .reset_index(drop=True)
    )


def get_problem_revision_statistics(tasks):
    """
    Analyse the revision history of each individual problem.
    """

    df = prepare_revision_data(tasks)

    if df.empty:
        return pd.DataFrame()

    results = []

    for problem_id, group in df.groupby("problem_id"):

        group = group.sort_values(
            by=["completed_at", "id"]
            if "completed_at" in group.columns
            else ["id"]
        )

        latest = group.iloc[-1]

        total = len(group)

        independent = int(
            (group["result"] == "independent").sum()
        )

        assisted = int(
            (group["result"] == "assisted").sum()
        )

        not_solved = int(
            (group["result"] == "not_solved").sum()
        )

        # Count completed revisions that were scheduled
        # at the shortest one-day interval.
        one_day_revisions = int(
            (group["interval_days"] == 1).sum()
        )

        difficult_results = assisted + not_solved

        if total < MIN_REVISIONS:
            status = "Building history"

        elif not_solved >= 2:
            status = "Repeatedly unsuccessful"

        elif difficult_results >= 2:
            status = "Recurring difficulty"

        elif independent / total >= 0.8:
            status = "Strong performance"

        else:
            status = "Needs monitoring"

        results.append({
            "problem_id": problem_id,
            "title": latest["title"],
            "topic": latest["topic"],
            "total_revisions": total,
            "independent": independent,
            "assisted": assisted,
            "not_solved": not_solved,
            "one_day_revisions": one_day_revisions,
            "latest_result": latest["result"],
            "status": status
        })

    return (
        pd.DataFrame(results)
        .sort_values(
            by=["not_solved", "assisted", "total_revisions"],
            ascending=[False, False, False]
        )
        .reset_index(drop=True)
    )


def get_recurring_struggles(tasks):
    """
    Identify problems with repeated difficulty.

    A problem is flagged when it has at least two
    completed revisions involving assistance or failure,
    or at least two completed one-day-interval revisions.
    """

    problem_df = get_problem_revision_statistics(tasks)

    if problem_df.empty:
        return pd.DataFrame()

    struggles = problem_df[
        (
            (problem_df["assisted"] + problem_df["not_solved"]) >= 2
        )
        |
        (problem_df["one_day_revisions"] >= 2)
    ].copy()

    return struggles.reset_index(drop=True)


def get_revision_recommendations(tasks):
    """
    Generate simple, explainable revision recommendations.
    """

    problem_df = get_problem_revision_statistics(tasks)
    topic_df = get_topic_revision_statistics(tasks)

    recommendations = []

    if problem_df.empty and topic_df.empty:
        return recommendations

    if not problem_df.empty:

        for _, problem in problem_df.iterrows():

            if problem["not_solved"] >= 2:

                recommendations.append({
                    "priority": "High",
                    "category": "Problem",
                    "name": problem["title"],
                    "reason": (
                        "This problem has been unsuccessful "
                        "in multiple completed revisions."
                    ),
                    "action": (
                        "Review the solution approach, "
                        "then solve a simpler related problem."
                    )
                })

            elif problem["assisted"] >= 2:

                recommendations.append({
                    "priority": "Medium",
                    "category": "Problem",
                    "name": problem["title"],
                    "reason": (
                        "You have needed help in multiple "
                        "completed revisions."
                    ),
                    "action": (
                        "Try solving it again without hints "
                        "and explain the approach aloud."
                    )
                })

            elif problem["one_day_revisions"] >= 2:

                recommendations.append({
                    "priority": "Medium",
                    "category": "Problem",
                    "name": problem["title"],
                    "reason": (
                        "This problem has appeared in multiple "
                        "one-day revision intervals."
                    ),
                    "action": (
                        "Review the underlying concept and "
                        "practise a similar problem."
                    )
                })

    if not topic_df.empty:

        for _, topic in topic_df.iterrows():

            if topic["total_revisions"] < MIN_REVISIONS:
                continue

            if topic["not_solved"] / topic["total_revisions"] >= 0.5:

                recommendations.append({
                    "priority": "High",
                    "category": "Topic",
                    "name": topic["topic"],
                    "reason": (
                        "At least half of the completed "
                        "revisions in this topic were unsuccessful."
                    ),
                    "action": (
                        "Revisit the topic fundamentals and "
                        "practise easier problems first."
                    )
                })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    recommendations.sort(
        key=lambda item: priority_order[item["priority"]]
    )

    return recommendations


def get_revision_insights(tasks):
    """
    Return all revision intelligence results together.
    """

    return {
        "overall": get_overall_revision_statistics(tasks),
        "topics": get_topic_revision_statistics(tasks),
        "problems": get_problem_revision_statistics(tasks),
        "struggles": get_recurring_struggles(tasks),
        "recommendations": get_revision_recommendations(tasks)
    }
