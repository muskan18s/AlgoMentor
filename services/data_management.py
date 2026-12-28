
import csv
import io
import sqlite3
import tempfile
import zipfile
from pathlib import Path

from database.db import get_connection


# Only these known application tables can be exported.
EXPORT_TABLES = [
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
]


def get_export_tables():
    """Return the list of tables available for export."""
    return EXPORT_TABLES.copy()


def export_table_to_csv(table_name):
    """
    Export one supported database table as CSV text.

    Raises ValueError for unsupported table names.
    """
    if table_name not in EXPORT_TABLES:
        raise ValueError("Unsupported table selected for export.")

    conn = get_connection()

    try:
        cursor = conn.execute(
            f'SELECT * FROM "{table_name}"'
        )

        output = io.StringIO(newline="")
        writer = csv.writer(output)

        # Write column names.
        column_names = [
            description[0]
            for description in cursor.description
        ]
        writer.writerow(column_names)

        # Write all records.
        writer.writerows(cursor.fetchall())

        return output.getvalue()

    finally:
        conn.close()


def export_all_tables_to_zip():
    """
    Export every supported table into a ZIP archive
    containing one CSV file per table.
    """
    output = io.BytesIO()

    with zipfile.ZipFile(
        output,
        mode="w",
        compression=zipfile.ZIP_DEFLATED
    ) as archive:

        for table_name in EXPORT_TABLES:
            csv_data = export_table_to_csv(table_name)

            archive.writestr(
                f"{table_name}.csv",
                csv_data.encode("utf-8-sig")
            )

    output.seek(0)
    return output.getvalue()


def create_database_backup():
    """
    Create a consistent SQLite backup and return its bytes.

    SQLite's backup API is used instead of simply copying
    the database file, so committed database contents are
    backed up consistently.
    """
    source_conn = get_connection()

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            backup_path = Path(temp_dir) / "algomentor_backup.db"

            backup_conn = sqlite3.connect(str(backup_path))

            try:
                source_conn.backup(backup_conn)
                backup_conn.commit()
            finally:
                backup_conn.close()

            return backup_path.read_bytes()

    finally:
        source_conn.close()


def get_database_statistics():
    """Return row counts for all supported tables."""
    conn = get_connection()

    try:
        statistics = {}

        for table_name in EXPORT_TABLES:
            result = conn.execute(
                f'SELECT COUNT(*) FROM "{table_name}"'
            ).fetchone()

            statistics[table_name] = result[0]

        return statistics

    finally:
        conn.close()


def get_total_record_count():
    """Return the total number of records across supported tables."""
    statistics = get_database_statistics()
    return sum(statistics.values())
