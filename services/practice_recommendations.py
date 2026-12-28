
import pandas as pd

from services.topic_mastery import (
    calculate_topic_mastery,
    MIN_ATTEMPTS
)


def get_practice_recommendations(attempts):

    mastery = calculate_topic_mastery(attempts)

    if mastery.empty:
        return []

    recommendations = []

    for _, row in mastery.iterrows():

        topic = row["topic"]
        total = row["total_attempts"]
        score = row["mastery_score"]
        status = row["status"]

        if status == "Needs Practice":

            recommendations.append({
                "topic": topic,
                "priority": "High",
                "reason": (
                    f"Your mastery score is {score}/100. "
                    "Revisit the fundamentals and solve "
                    "more problems independently."
                ),
                "action": (
                    "Review the concept, then solve 2–3 "
                    "problems without looking at solutions."
                )
            })

        elif status == "Developing":

            recommendations.append({
                "topic": topic,
                "priority": "Medium",
                "reason": (
                    f"Your current mastery score is {score}/100. "
                    "You have some progress, but consistency "
                    "can improve."
                ),
                "action": (
                    "Practise a new problem and revisit "
                    "previous mistakes."
                )
            })

        elif status == "Not Enough Data":

            recommendations.append({
                "topic": topic,
                "priority": "Medium",
                "reason": (
                    f"Only {total} attempts are recorded. "
                    "There is not enough evidence to estimate "
                    "mastery reliably."
                ),
                "action": (
                    f"Record at least {MIN_ATTEMPTS} attempts "
                    "before evaluating this topic."
                )
            })

        elif status == "Mastered":

            recommendations.append({
                "topic": topic,
                "priority": "Maintain",
                "reason": (
                    f"Your current mastery score is {score}/100. "
                    "Keep this topic active."
                ),
                "action": (
                    "Try an occasional medium or hard problem "
                    "to maintain your understanding."
                )
            })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Maintain": 2
    }

    recommendations.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            item["topic"]
        )
    )

    return recommendations


def get_learning_insights(attempts):

    mastery = calculate_topic_mastery(attempts)

    recommendations = get_practice_recommendations(
        attempts
    )

    if mastery.empty:

        return {
            "weakest_topic": None,
            "strongest_topic": None,
            "recommendations": recommendations,
            "total_recommendations": 0
        }

    scored = mastery.dropna(
        subset=["mastery_score"]
    )

    if scored.empty:

        weakest = None
        strongest = None

    else:

        weakest_row = scored.iloc[0]
        strongest_row = scored.iloc[-1]

        weakest = {
            "topic": weakest_row["topic"],
            "score": weakest_row["mastery_score"]
        }

        strongest = {
            "topic": strongest_row["topic"],
            "score": strongest_row["mastery_score"]
        }

    return {
        "weakest_topic": weakest,
        "strongest_topic": strongest,
        "recommendations": recommendations,
        "total_recommendations": len(recommendations)
    }
