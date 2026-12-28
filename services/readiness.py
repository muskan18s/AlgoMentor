
WEIGHTS = {
    "DSA": 35,
    "Core CS": 25,
    "Aptitude": 20,
    "Mock Interviews": 20
}


def get_performance_status(score):
    if score is None:
        return "Not Started"

    if score >= 80:
        return "Strong"

    if score >= 60:
        return "Developing"

    if score >= 40:
        return "Needs Improvement"

    return "Early Stage"


def calculate_dsa_score(attempts):
    if not attempts:
        return None, {
            "total_attempts": 0,
            "independent_rate": 0,
            "known_outcomes": 0,
            "success_rate": None
        }

    total_attempts = len(attempts)

    independent_attempts = sum(
        int(attempt.get("independent", 0))
        for attempt in attempts
    )

    independent_rate = (
        independent_attempts / total_attempts * 100
    )

    known_attempts = [
        attempt for attempt in attempts
        if attempt.get("solved") is not None
    ]

    known_outcomes = len(known_attempts)

    if known_outcomes:
        successful_attempts = sum(
            int(attempt["solved"])
            for attempt in known_attempts
        )

        success_rate = (
            successful_attempts / known_outcomes * 100
        )

        score = (
            0.60 * independent_rate
            + 0.40 * success_rate
        )

    else:
        success_rate = None
        score = independent_rate

    return round(score, 2), {
        "total_attempts": total_attempts,
        "independent_rate": round(independent_rate, 2),
        "known_outcomes": known_outcomes,
        "success_rate": (
            round(success_rate, 2)
            if success_rate is not None else None
        )
    }


def calculate_core_cs_score(cs_topics):
    if not cs_topics:
        return None, {
            "total_topics": 0,
            "completed": 0,
            "completion_rate": 0,
            "average_confidence": 0
        }

    total = len(cs_topics)

    completed = sum(
        1 for topic in cs_topics
        if topic["status"] == "Completed"
    )

    completion_rate = completed / total * 100

    average_confidence = (
        sum(topic["confidence"] for topic in cs_topics)
        / total
    )

    confidence_score = average_confidence / 5 * 100

    score = (
        0.70 * completion_rate
        + 0.30 * confidence_score
    )

    return round(score, 2), {
        "total_topics": total,
        "completed": completed,
        "completion_rate": round(completion_rate, 2),
        "average_confidence": round(
            average_confidence, 2
        )
    }


def calculate_aptitude_score(aptitude_attempts):
    if not aptitude_attempts:
        return None, {
            "total_sessions": 0,
            "total_questions": 0,
            "correct_answers": 0,
            "accuracy": 0
        }

    total_questions = sum(
        attempt["total_questions"]
        for attempt in aptitude_attempts
    )

    correct_answers = sum(
        attempt["correct_answers"]
        for attempt in aptitude_attempts
    )

    if total_questions == 0:
        return None, {
            "total_sessions": len(aptitude_attempts),
            "total_questions": 0,
            "correct_answers": 0,
            "accuracy": 0
        }

    accuracy = correct_answers / total_questions * 100

    return round(accuracy, 2), {
        "total_sessions": len(aptitude_attempts),
        "total_questions": total_questions,
        "correct_answers": correct_answers,
        "accuracy": round(accuracy, 2)
    }


def calculate_interview_score(interview_responses):
    if not interview_responses:
        return None, {
            "total_answers": 0,
            "average_rating": 0,
            "strong_rate": 0
        }

    total = len(interview_responses)

    average_rating = (
        sum(
            response["self_rating"]
            for response in interview_responses
        ) / total
    )

    strong_answers = sum(
        1 for response in interview_responses
        if response["outcome"] == "Strong"
    )

    strong_rate = strong_answers / total * 100

    rating_score = average_rating / 5 * 100

    score = (
        0.70 * rating_score
        + 0.30 * strong_rate
    )

    return round(score, 2), {
        "total_answers": total,
        "average_rating": round(average_rating, 2),
        "strong_rate": round(strong_rate, 2)
    }


def get_readiness_recommendations(domains):
    recommendations = []

    for domain, data in domains.items():

        score = data["score"]

        if score is None:

            recommendations.append({
                "area": domain,
                "priority": "Start",
                "message": (
                    f"Start recording your {domain} preparation "
                    "progress to generate meaningful insights."
                )
            })

        elif score < 40:

            recommendations.append({
                "area": domain,
                "priority": "High",
                "message": (
                    f"{domain} needs significant attention. "
                    "Revisit the fundamentals and practise "
                    "consistently."
                )
            })

        elif score < 60:

            recommendations.append({
                "area": domain,
                "priority": "High",
                "message": (
                    f"Your {domain} preparation needs improvement. "
                    "Focus on weaker topics and review your mistakes."
                )
            })

        elif score < 80:

            recommendations.append({
                "area": domain,
                "priority": "Medium",
                "message": (
                    f"Continue improving {domain} through "
                    "regular practice and revision."
                )
            })

        else:

            recommendations.append({
                "area": domain,
                "priority": "Maintain",
                "message": (
                    f"{domain} is performing well. "
                    "Maintain your progress with regular practice."
                )
            })

    priority_order = {
        "High": 0,
        "Start": 1,
        "Medium": 2,
        "Maintain": 3
    }

    recommendations.sort(
        key=lambda item: priority_order[item["priority"]]
    )

    return recommendations


def calculate_internship_readiness(
    attempts,
    cs_topics,
    aptitude_attempts,
    interview_responses
):
    dsa_score, dsa_details = calculate_dsa_score(attempts)

    cs_score, cs_details = calculate_core_cs_score(cs_topics)

    aptitude_score, aptitude_details = (
        calculate_aptitude_score(aptitude_attempts)
    )

    interview_score, interview_details = (
        calculate_interview_score(interview_responses)
    )

    domains = {
        "DSA": {
            "score": dsa_score,
            "weight": WEIGHTS["DSA"],
            "status": get_performance_status(dsa_score),
            "details": dsa_details
        },
        "Core CS": {
            "score": cs_score,
            "weight": WEIGHTS["Core CS"],
            "status": get_performance_status(cs_score),
            "details": cs_details
        },
        "Aptitude": {
            "score": aptitude_score,
            "weight": WEIGHTS["Aptitude"],
            "status": get_performance_status(aptitude_score),
            "details": aptitude_details
        },
        "Mock Interviews": {
            "score": interview_score,
            "weight": WEIGHTS["Mock Interviews"],
            "status": get_performance_status(interview_score),
            "details": interview_details
        }
    }

    available_domains = [
        data for data in domains.values()
        if data["score"] is not None
    ]

    if not available_domains:

        overall_score = None
        available_weight = 0

    else:

        available_weight = sum(
            data["weight"]
            for data in available_domains
        )

        weighted_total = sum(
            data["score"] * data["weight"]
            for data in available_domains
        )

        overall_score = round(
            weighted_total / available_weight,
            2
        )

    recommendations = get_readiness_recommendations(domains)

    return {
        "overall_score": overall_score,
        "overall_status": get_performance_status(
            overall_score
        ),
        "available_weight": available_weight,
        "domains": domains,
        "recommendations": recommendations
    }
