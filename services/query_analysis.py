
def explain_query_plan(connection, query, params=()):
    """
    Return SQLite's execution plan for a query.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    cursor = connection.execute(
        "EXPLAIN QUERY PLAN " + query,
        params
    )

    return [
        {
            "id": row[0],
            "parent": row[1],
            "detail": row[3],
        }
        for row in cursor.fetchall()
    ]


def summarize_query_plan(plan):
    """
    Classify the query plan into basic execution categories.
    """
    details = [
        item["detail"].upper()
        for item in plan
    ]

    uses_index = any(
        "USING INDEX" in detail
        or "USING COVERING INDEX" in detail
        for detail in details
    )

    uses_scan = any(
        "SCAN " in detail
        for detail in details
    )

    return {
        "uses_index": uses_index,
        "uses_table_scan": uses_scan,
        "steps": len(plan),
        "details": [item["detail"] for item in plan],
    }
