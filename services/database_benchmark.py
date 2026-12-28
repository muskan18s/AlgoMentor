
from database.db import get_connection
from services.performance import benchmark_query


def benchmark_database(iterations=50):
    """
    Benchmark important read queries on the actual
    AlgoMentor database.
    """

    queries = {
        "All Problems": """
            SELECT * FROM problems
        """,

        "All Attempts": """
            SELECT * FROM attempts
        """,

        "Attempts With Problem Details": """
            SELECT
                a.*,
                p.title,
                p.topic,
                p.difficulty
            FROM attempts a
            LEFT JOIN problems p
                ON a.problem_id = p.id
        """,

        "Revision Tasks": """
            SELECT * FROM revision_tasks
        """,

        "Core CS Topics": """
            SELECT * FROM cs_topics
        """,

        "Aptitude Attempts": """
            SELECT * FROM aptitude_attempts
        """,

        "Interview Responses": """
            SELECT * FROM interview_responses
        """,
    }

    connection = get_connection()

    try:
        results = []

        for query_name, query in queries.items():

            try:
                metrics = benchmark_query(
                    connection,
                    query,
                    iterations=iterations
                )

                results.append({
                    "query": query_name,
                    **metrics
                })

            except Exception as error:
                results.append({
                    "query": query_name,
                    "error": str(error)
                })

        return results

    finally:
        connection.close()
