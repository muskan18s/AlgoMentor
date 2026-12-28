"""Read-only data-quality checks for the AlgoMentor SQLite database."""

from database.db import get_connection


REQUIRED_TABLES = {
    "problems",
    "attempts",
    "revision_tasks",
    "cs_topics",
    "aptitude_topics",
    "aptitude_attempts",
    "interview_questions",
    "interview_sessions",
    "interview_responses",
    "recommendation_experiments",
}


def _count(connection, query):
    return int(connection.execute(query).fetchone()[0])


def run_data_quality_check(connection=None):
    """Inspect database consistency without changing any stored records.

    Pass an existing SQLite connection for tests or custom workflows. When no
    connection is supplied, this function creates and closes its own.
    """
    owns_connection = connection is None
    if owns_connection:
        connection = get_connection()

    checks = []

    def add_check(name, count, severity, details):
        checks.append({
            "name": name,
            "issue_count": int(count),
            "severity": severity if count else "None",
            "details": details,
            "passed": int(count) == 0,
        })

    try:
        existing_tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }

        missing_tables = REQUIRED_TABLES - existing_tables
        add_check(
            "Required database tables",
            len(missing_tables),
            "Error",
            (
                "Missing tables: " + ", ".join(sorted(missing_tables))
                if missing_tables else "All required tables are present."
            ),
        )

        integrity_rows = connection.execute("PRAGMA integrity_check").fetchall()
        integrity_messages = [str(row[0]) for row in integrity_rows]
        integrity_errors = [message for message in integrity_messages if message.lower() != "ok"]
        add_check(
            "SQLite integrity",
            len(integrity_errors),
            "Error",
            "; ".join(integrity_errors) if integrity_errors else "SQLite integrity check passed.",
        )

        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
        add_check(
            "Foreign-key relationships",
            len(foreign_key_errors),
            "Error",
            (
                f"Found {len(foreign_key_errors)} foreign-key violation(s)."
                if foreign_key_errors else "No foreign-key violations found."
            ),
        )

        queries = [
            (
                "Blank problem titles",
                "SELECT COUNT(*) FROM problems WHERE title IS NULL OR TRIM(title) = ''",
                "Warning",
                "Problem records should have a descriptive title.",
            ),
            (
                "Invalid attempt durations",
                "SELECT COUNT(*) FROM attempts WHERE time_taken IS NULL OR time_taken <= 0",
                "Error",
                "Attempt durations must be greater than zero.",
            ),
            (
                "Inconsistent independent outcomes",
                "SELECT COUNT(*) FROM attempts WHERE independent = 1 AND (solved IS NULL OR solved = 0)",
                "Warning",
                "An attempt marked independent should also be marked solved.",
            ),
            (
                "Invalid revision statuses",
                "SELECT COUNT(*) FROM revision_tasks WHERE status NOT IN ('pending', 'completed') OR status IS NULL",
                "Error",
                "Revision status must be pending or completed.",
            ),
            (
                "Invalid aptitude scores",
                "SELECT COUNT(*) FROM aptitude_attempts WHERE total_questions <= 0 OR correct_answers < 0 OR correct_answers > total_questions",
                "Error",
                "Correct answers must be between zero and total questions.",
            ),
            (
                "Invalid interview response ratings",
                "SELECT COUNT(*) FROM interview_responses WHERE self_rating < 1 OR self_rating > 5 OR self_rating IS NULL",
                "Error",
                "Interview self-ratings must be between one and five.",
            ),
        ]

        for name, query, severity, details in queries:
            table_name = query.split("FROM", 1)[1].strip().split()[0]
            if table_name not in existing_tables:
                add_check(name, 1, "Error", f"Cannot run check: table '{table_name}' is missing.")
                continue
            issue_count = _count(connection, query)
            add_check(name, issue_count, severity, details)

        issue_count = sum(not item["passed"] for item in checks)
        error_count = sum(
            item["issue_count"] for item in checks if item["severity"] == "Error"
        )
        warning_count = sum(
            item["issue_count"] for item in checks if item["severity"] == "Warning"
        )

        if error_count:
            status = "Issues Found"
        elif warning_count:
            status = "Warnings"
        else:
            status = "Healthy"

        return {
            "status": status,
            "total_checks": len(checks),
            "passed_checks": sum(item["passed"] for item in checks),
            "failed_checks": issue_count,
            "error_count": error_count,
            "warning_count": warning_count,
            "checks": checks,
        }
    finally:
        if owns_connection:
            connection.close()
