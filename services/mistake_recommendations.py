
from services.weakness_patterns import (
    get_recurring_patterns,
    get_pattern_topic_details
)


PRACTICE_ACTIONS = {
    "Problem Decomposition": (
        "Before coding, write down the input, output, "
        "constraints and a possible brute-force approach. "
        "Then derive an optimized approach."
    ),
    "Logical Reasoning": (
        "Dry-run your conditions on small examples. "
        "Write down the invariant your algorithm must maintain."
    ),
    "Edge Case Handling": (
        "Test empty inputs, single elements, duplicates, "
        "minimum and maximum values, and boundary conditions."
    ),
    "Complexity Analysis": (
        "Estimate time and space complexity before coding. "
        "Compare the expected complexity with the constraints."
    ),
    "Implementation Accuracy": (
        "Separate the algorithm into small steps. "
        "Test each step with a hand-worked example."
    ),
    "Independent Problem Solving": (
        "Attempt the problem independently for a fixed period. "
        "Use hints progressively rather than immediately "
        "reading the complete editorial."
    ),
    "Unclassified": (
        "Record a more specific mistake category next time "
        "so the system can provide a targeted recommendation."
    )
}


def get_mistake_recommendations(attempts):

    recurring = get_recurring_patterns(attempts)

    if recurring.empty:
        return []

    topic_details = get_pattern_topic_details(attempts)

    recommendations = []

    for _, row in recurring.iterrows():

        pattern = row["pattern"]
        occurrences = int(row["occurrences"])

        if occurrences < 2:
            continue

        related_topics = []

        if not topic_details.empty:

            matching = topic_details[
                topic_details["pattern"] == pattern
            ]

            related_topics = (
                matching["topic"].head(3).tolist()
            )

        recommendations.append({
            "pattern": pattern,
            "priority": row["priority"],
            "occurrences": occurrences,
            "affected_topics": int(
                row["affected_topics"]
            ),
            "topics": related_topics,
            "reason": (
                f"This pattern appeared {occurrences} times "
                f"across {row['affected_topics']} topic(s)."
            ),
            "action": PRACTICE_ACTIONS.get(
                pattern,
                PRACTICE_ACTIONS["Unclassified"]
            )
        })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    recommendations.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            -item["occurrences"]
        )
    )

    return recommendations


def get_mistake_learning_insights(attempts):

    recurring = get_recurring_patterns(attempts)

    recommendations = get_mistake_recommendations(
        attempts
    )

    if recurring.empty:

        return {
            "most_common_pattern": None,
            "recurring_count": 0,
            "high_priority_count": 0,
            "recommendations": recommendations
        }

    return {
        "most_common_pattern": (
            recurring.iloc[0]["pattern"]
        ),
        "recurring_count": int(
            (recurring["status"] == "Recurring").sum()
        ),
        "high_priority_count": int(
            (recurring["priority"] == "High").sum()
        ),
        "recommendations": recommendations
    }
