
from database.db import get_connection


def run_database_health_check(connection=None):
    """
    Check SQLite integrity, foreign keys, table names,
    and record counts.

    If no connection is supplied, use AlgoMentor's database.
    """
    owns_connection = connection is None

    if owns_connection:
        connection = get_connection()

    try:
        integrity_result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        table_rows = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        table_names = [row[0] for row in table_rows]

        table_counts = {}

        for table_name in table_names:
            safe_name = table_name.replace('"', '""')

            result = connection.execute(
                f'SELECT COUNT(*) FROM "{safe_name}"'
            ).fetchone()

            table_counts[table_name] = result[0]

        is_healthy = (
            integrity_result == "ok"
            and len(foreign_key_violations) == 0
        )

        return {
            "status": "Healthy" if is_healthy else "Issues Found",
            "integrity": integrity_result,
            "foreign_key_violations": len(foreign_key_violations),
            "tables": table_names,
            "table_counts": table_counts,
            "total_records": sum(table_counts.values()),
        }

    finally:
        if owns_connection:
            connection.close()
