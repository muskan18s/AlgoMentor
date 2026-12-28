
from database.db import get_connection


INDEX_DEFINITIONS = {
    "idx_attempts_problem_id":
        "CREATE INDEX IF NOT EXISTS idx_attempts_problem_id "
        "ON attempts(problem_id)",

    "idx_attempts_attempted_at":
        "CREATE INDEX IF NOT EXISTS idx_attempts_attempted_at "
        "ON attempts(attempted_at)",

    "idx_revision_status_date":
        "CREATE INDEX IF NOT EXISTS idx_revision_status_date "
        "ON revision_tasks(status, scheduled_date)",

    "idx_aptitude_topic_date":
        "CREATE INDEX IF NOT EXISTS idx_aptitude_topic_date "
        "ON aptitude_attempts(topic_id, practiced_at)",

    "idx_interview_responses_created_at":
        "CREATE INDEX IF NOT EXISTS idx_interview_responses_created_at "
        "ON interview_responses(created_at)",
}


def create_database_indexes(connection=None):
    """
    Create selected performance indexes.

    Can use an existing connection or open its own connection.
    """
    owns_connection = connection is None

    if owns_connection:
        connection = get_connection()

    try:
        for sql in INDEX_DEFINITIONS.values():
            connection.execute(sql)

        if owns_connection:
            connection.commit()

        return list(INDEX_DEFINITIONS.keys())

    except Exception:
        if owns_connection:
            connection.rollback()
        raise

    finally:
        if owns_connection:
            connection.close()


def get_database_indexes(connection=None):
    """
    Return all explicitly created indexes in the database.
    """
    owns_connection = connection is None

    if owns_connection:
        connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                name,
                tbl_name
            FROM sqlite_master
            WHERE type = 'index'
              AND name NOT LIKE 'sqlite_autoindex_%'
            ORDER BY tbl_name, name
        """).fetchall()

        return [
            {
                "name": row["name"],
                "table": row["tbl_name"],
            }
            for row in rows
        ]

    finally:
        if owns_connection:
            connection.close()
