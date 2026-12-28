
from database.db import get_connection
from services.performance import benchmark_query
from services.query_analysis import explain_query_plan


INDEXED_QUERIES = {
    "Attempts by Problem": (
        "SELECT * FROM attempts WHERE problem_id = ?",
        (1,),
    ),

    "Attempts by Date": (
        "SELECT * FROM attempts WHERE attempted_at >= ?",
        ("2000-01-01",),
    ),

    "Pending Revisions by Date": (
        "SELECT * FROM revision_tasks "
        "WHERE status = ? AND scheduled_date >= ?",
        ("pending", "2000-01-01"),
    ),

    "Aptitude by Topic and Date": (
        "SELECT * FROM aptitude_attempts "
        "WHERE topic_id = ? AND practiced_at >= ?",
        (1, "2000-01-01"),
    ),

    "Interview Responses by Date": (
        "SELECT * FROM interview_responses WHERE created_at >= ?",
        ("2000-01-01",),
    ),
}


def benchmark_indexed_queries(iterations=50):
    connection = get_connection()

    try:
        results = []

        for name, (query, params) in INDEXED_QUERIES.items():
            metrics = benchmark_query(
                connection,
                query,
                params=params,
                iterations=iterations,
            )

            plan = explain_query_plan(
                connection,
                query,
                params=params,
            )

            results.append({
                "query": name,
                **metrics,
                "query_plan": [
                    item["detail"] for item in plan
                ],
            })

        return results

    finally:
        connection.close()
