
import sqlite3
from pathlib import Path
from datetime import date
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "algomentor.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn



def initialize_database():
    """Create tables and safely migrate older databases."""

    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                platform TEXT NOT NULL,
                topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                time_taken INTEGER NOT NULL CHECK(time_taken > 0),
                independent INTEGER NOT NULL CHECK(independent IN (0, 1)),
                approach TEXT NOT NULL,
                mistake TEXT NOT NULL,
                notes TEXT,
                solved INTEGER CHECK(solved IN (0, 1)),
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(problem_id)
                    REFERENCES problems(id)
                    ON DELETE CASCADE
            )
        """)

        # Migration for databases created before Day 3.
        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(attempts)"
            ).fetchall()
        ]

        if "solved" not in columns:
            conn.execute("""
                ALTER TABLE attempts
                ADD COLUMN solved INTEGER CHECK(solved IN (0, 1))
            """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS revision_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                scheduled_date DATE NOT NULL,
                interval_days INTEGER NOT NULL
                    CHECK(interval_days > 0),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending', 'completed')),
                completed_at TIMESTAMP,
                result TEXT CHECK(
                    result IN (
                        'independent',
                        'assisted',
                        'not_solved'
                    )
                    OR result IS NULL
                ),
                FOREIGN KEY(problem_id)
                    REFERENCES problems(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS cs_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                topic TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Not Started'
                    CHECK(status IN (
                        'Not Started',
                        'In Progress',
                        'Completed'
                    )),
                confidence INTEGER NOT NULL DEFAULT 1
                    CHECK(confidence BETWEEN 1 AND 5),
                notes TEXT DEFAULT '',
                last_revised DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(subject, topic)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS aptitude_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                section TEXT NOT NULL,
                topic TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(section, topic)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS aptitude_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                total_questions INTEGER NOT NULL
                    CHECK(total_questions > 0),
                correct_answers INTEGER NOT NULL
                    CHECK(
                        correct_answers >= 0
                        AND correct_answers <= total_questions
                    ),
                time_taken REAL NOT NULL
                    CHECK(time_taken > 0),
                notes TEXT DEFAULT '',
                practiced_at DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(topic_id)
                    REFERENCES aptitude_topics(id)
                    ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS interview_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL CHECK(
                    category IN ('DSA', 'Core CS', 'Behavioural')
                ),
                subject TEXT NOT NULL DEFAULT '',
                topic TEXT NOT NULL,
                question TEXT NOT NULL,
                difficulty TEXT NOT NULL CHECK(
                    difficulty IN (
                        'Easy',
                        'Medium',
                        'Hard',
                        'Not Applicable'
                    )
                ),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS interview_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_type TEXT NOT NULL CHECK(
                    session_type IN (
                        'DSA',
                        'Core CS',
                        'Behavioural',
                        'Mixed'
                    )
                ),
                interview_date DATE NOT NULL,
                duration_minutes INTEGER NOT NULL
                    CHECK(duration_minutes > 0),
                overall_rating INTEGER NOT NULL
                    CHECK(overall_rating BETWEEN 1 AND 5),
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS interview_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                answer_notes TEXT DEFAULT '',
                self_rating INTEGER NOT NULL
                    CHECK(self_rating BETWEEN 1 AND 5),
                outcome TEXT NOT NULL CHECK(
                    outcome IN ('Strong', 'Partial', 'Needs Work')
                ),
                needs_revisit INTEGER NOT NULL DEFAULT 0
                    CHECK(needs_revisit IN (0, 1)),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(session_id)
                    REFERENCES interview_sessions(id)
                    ON DELETE CASCADE,

                FOREIGN KEY(question_id)
                    REFERENCES interview_questions(id)
                    ON DELETE CASCADE,

                UNIQUE(session_id, question_id)
            )
        """)

        # Day 12: Recommendation Evaluation
        conn.execute("""
            CREATE TABLE IF NOT EXISTS recommendation_experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern TEXT NOT NULL,
                topic TEXT NOT NULL DEFAULT 'All Topics',
                recommendation TEXT NOT NULL,
                start_date DATE NOT NULL,
                evaluation_days INTEGER NOT NULL DEFAULT 14
                    CHECK(evaluation_days > 0),
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



def add_problem(title, platform, topic, difficulty, url=""):
    """Insert a new coding problem."""
    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO problems
        (title, platform, topic, difficulty, url)
        VALUES (?, ?, ?, ?, ?)
    """, (title, platform, topic, difficulty, url))

    problem_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return problem_id


def add_attempt(
    problem_id,
    time_taken,
    independent,
    approach,
    mistake,
    notes="",
    solved=None
):
    """Record an attempt, including its solve outcome."""

    if solved is not None:
        solved = int(bool(solved))

    independent = int(bool(independent))

    if solved == 0:
        independent = 0

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO attempts
            (
                problem_id,
                time_taken,
                independent,
                approach,
                mistake,
                notes,
                solved
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            problem_id,
            time_taken,
            independent,
            approach,
            mistake,
            notes,
            solved
        ))

        conn.commit()

    finally:
        conn.close()

def get_all_problems():
    """Return all registered problems."""
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM problems
        ORDER BY created_at DESC, id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_all_attempts():
    """Return all attempts along with their problem details."""
    conn = get_connection()

    rows = conn.execute("""
        SELECT
            a.id,
            a.problem_id,
            p.title,
            p.platform,
            p.topic,
            p.difficulty,
            a.time_taken,
            a.independent,
            a.approach,
            a.mistake,
            a.notes,
            a.solved,
            a.attempted_at
        FROM attempts a
        JOIN problems p ON a.problem_id = p.id
        ORDER BY a.attempted_at DESC, a.id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]
def add_revision_task(problem_id, scheduled_date, interval_days=1):

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO revision_tasks (
            problem_id,
            scheduled_date,
            interval_days
        )
        VALUES (?, ?, ?)
    """, (
        problem_id,
        scheduled_date,
        interval_days
    ))

    task_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return task_id
def get_revision_tasks():

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            r.id,
            r.problem_id,
            p.title,
            p.topic,
            p.difficulty,
            p.platform,
            p.url,
            r.scheduled_date,
            r.interval_days,
            r.status,
            r.completed_at,
            r.result

        FROM revision_tasks r

        JOIN problems p
            ON r.problem_id = p.id

        ORDER BY
            r.scheduled_date ASC,
            r.id ASC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]
def complete_revision_task(task_id, result):

    allowed_results = {
        "independent",
        "assisted",
        "not_solved"
    }

    if result not in allowed_results:
        raise ValueError("Invalid revision result.")

    conn = get_connection()

    cursor = conn.execute("""
        UPDATE revision_tasks

        SET
            status = 'completed',
            completed_at = CURRENT_TIMESTAMP,
            result = ?

        WHERE
            id = ?
            AND status = 'pending'
    """, (result, task_id))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated
def get_latest_completed_revision(problem_id):

    conn = get_connection()

    row = conn.execute("""
        SELECT *
        FROM revision_tasks

        WHERE
            problem_id = ?
            AND status = 'completed'

        ORDER BY
            completed_at DESC,
            id DESC

        LIMIT 1
    """, (problem_id,)).fetchone()

    conn.close()

    return dict(row) if row else None
def add_cs_topic(subject, topic, status="Not Started",
                 confidence=1, notes="", last_revised=None):

    allowed_subjects = {
        "OS",
        "DBMS",
        "Computer Networks",
        "OOP"
    }

    allowed_statuses = {
        "Not Started",
        "In Progress",
        "Completed"
    }

    if subject not in allowed_subjects:
        raise ValueError("Invalid subject.")

    if not topic.strip():
        raise ValueError("Topic name cannot be empty.")

    if status not in allowed_statuses:
        raise ValueError("Invalid preparation status.")

    if not 1 <= confidence <= 5:
        raise ValueError("Confidence must be between 1 and 5.")

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO cs_topics (
                subject, topic, status, confidence,
                notes, last_revised
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            subject,
            topic.strip(),
            status,
            confidence,
            notes,
            last_revised
        ))

        topic_id = cursor.lastrowid
        conn.commit()
        return topic_id

    except sqlite3.IntegrityError:
        raise ValueError(
            "This topic already exists under this subject."
        )

    finally:
        conn.close()


def get_cs_topics():
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM cs_topics
        ORDER BY subject ASC, topic ASC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def update_cs_topic(
    topic_id,
    status,
    confidence,
    notes,
    last_revised
):

    allowed_statuses = {
        "Not Started",
        "In Progress",
        "Completed"
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid preparation status.")

    if not 1 <= confidence <= 5:
        raise ValueError("Confidence must be between 1 and 5.")

    conn = get_connection()

    cursor = conn.execute("""
        UPDATE cs_topics
        SET status = ?,
            confidence = ?,
            notes = ?,
            last_revised = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (
        status,
        confidence,
        notes,
        last_revised,
        topic_id
    ))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


def delete_cs_topic(topic_id):
    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM cs_topics
        WHERE id = ?
    """, (topic_id,))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted
def add_aptitude_topic(section, topic):

    allowed_sections = {
        "Quantitative Aptitude",
        "Logical Reasoning",
        "Verbal Ability"
    }

    if section not in allowed_sections:
        raise ValueError("Invalid aptitude section.")

    if not topic.strip():
        raise ValueError("Topic name cannot be empty.")

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO aptitude_topics (section, topic)
            VALUES (?, ?)
        """, (section, topic.strip()))

        topic_id = cursor.lastrowid

        conn.commit()
        return topic_id

    except sqlite3.IntegrityError:
        raise ValueError(
            "This topic already exists in this section."
        )

    finally:
        conn.close()


def get_aptitude_topics():

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM aptitude_topics
        ORDER BY section ASC, topic ASC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def add_aptitude_attempt(
    topic_id,
    total_questions,
    correct_answers,
    time_taken,
    notes="",
    practiced_at=None
):

    if total_questions <= 0:
        raise ValueError(
            "Total questions must be greater than zero."
        )

    if not 0 <= correct_answers <= total_questions:
        raise ValueError(
            "Correct answers must be between zero and total questions."
        )

    if time_taken <= 0:
        raise ValueError(
            "Time taken must be greater than zero."
        )

    if practiced_at is None:
        practiced_at = date.today().isoformat()

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO aptitude_attempts (
                topic_id,
                total_questions,
                correct_answers,
                time_taken,
                notes,
                practiced_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            topic_id,
            total_questions,
            correct_answers,
            time_taken,
            notes,
            practiced_at
        ))

        attempt_id = cursor.lastrowid

        conn.commit()
        return attempt_id

    except sqlite3.IntegrityError:
        raise ValueError(
            "The selected aptitude topic does not exist."
        )

    finally:
        conn.close()


def get_aptitude_attempts():

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            a.id,
            a.topic_id,
            t.section,
            t.topic,
            a.total_questions,
            a.correct_answers,
            a.time_taken,
            a.notes,
            a.practiced_at,
            a.created_at
        FROM aptitude_attempts a
        JOIN aptitude_topics t
            ON a.topic_id = t.id
        ORDER BY a.practiced_at DESC, a.id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def delete_aptitude_topic(topic_id):

    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM aptitude_topics
        WHERE id = ?
    """, (topic_id,))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted
def add_interview_question(
    category,
    subject,
    topic,
    question,
    difficulty
):
    allowed_categories = {"DSA", "Core CS", "Behavioural"}
    allowed_difficulties = {
        "Easy", "Medium", "Hard", "Not Applicable"
    }

    if category not in allowed_categories:
        raise ValueError("Invalid interview category.")

    if difficulty not in allowed_difficulties:
        raise ValueError("Invalid difficulty.")

    if not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if category == "Core CS" and not subject.strip():
        raise ValueError("Subject is required for Core CS.")

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO interview_questions
        (category, subject, topic, question, difficulty)
        VALUES (?, ?, ?, ?, ?)
    """, (
        category,
        subject.strip(),
        topic.strip(),
        question.strip(),
        difficulty
    ))

    question_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return question_id


def get_interview_questions(category=None):
    conn = get_connection()

    if category:
        rows = conn.execute("""
            SELECT *
            FROM interview_questions
            WHERE category = ?
            ORDER BY created_at DESC, id DESC
        """, (category,)).fetchall()
    else:
        rows = conn.execute("""
            SELECT *
            FROM interview_questions
            ORDER BY created_at DESC, id DESC
        """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def delete_interview_question(question_id):
    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM interview_questions
        WHERE id = ?
    """, (question_id,))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted
def add_interview_session(
    session_type,
    duration_minutes,
    overall_rating,
    notes="",
    interview_date=None
):
    from datetime import date

    allowed_types = {
        "DSA", "Core CS", "Behavioural", "Mixed"
    }

    if session_type not in allowed_types:
        raise ValueError("Invalid interview type.")

    if duration_minutes <= 0:
        raise ValueError("Duration must be positive.")

    if not 1 <= overall_rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    if interview_date is None:
        interview_date = date.today().isoformat()

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO interview_sessions
        (
            session_type,
            interview_date,
            duration_minutes,
            overall_rating,
            notes
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        session_type,
        interview_date,
        duration_minutes,
        overall_rating,
        notes
    ))

    session_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return session_id


def get_interview_sessions():
    conn = get_connection()

    rows = conn.execute("""
        SELECT
            s.*,
            COUNT(r.id) AS questions_attempted
        FROM interview_sessions s
        LEFT JOIN interview_responses r
            ON s.id = r.session_id
        GROUP BY s.id
        ORDER BY s.interview_date DESC, s.id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]

def add_interview_response(
    session_id,
    question_id,
    answer_notes="",
    self_rating=3,
    outcome="Partial",
    needs_revisit=None
):
    allowed_outcomes = {
        "Strong", "Partial", "Needs Work"
    }

    if not 1 <= self_rating <= 5:
        raise ValueError("Self-rating must be between 1 and 5.")

    if outcome not in allowed_outcomes:
        raise ValueError("Invalid interview outcome.")

    if needs_revisit is None:
        needs_revisit = outcome != "Strong"

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO interview_responses
            (
                session_id,
                question_id,
                answer_notes,
                self_rating,
                outcome,
                needs_revisit
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            question_id,
            answer_notes,
            self_rating,
            outcome,
            int(needs_revisit)
        ))

        response_id = cursor.lastrowid

        conn.commit()

        return response_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



def get_interview_responses(session_id=None):
    conn = get_connection()

    query = """
        SELECT
            r.id,
            r.session_id,
            r.question_id,
            r.answer_notes,
            r.self_rating,
            r.outcome,
            r.needs_revisit,
            r.created_at,

            q.category,
            q.subject,
            q.topic,
            q.question,
            q.difficulty,

            s.session_type,
            s.interview_date

        FROM interview_responses r

        JOIN interview_questions q
            ON r.question_id = q.id

        JOIN interview_sessions s
            ON r.session_id = s.id
    """

    if session_id is not None:
        rows = conn.execute(
            query + """
                WHERE r.session_id = ?
                ORDER BY r.id DESC
            """,
            (session_id,)
        ).fetchall()
    else:
        rows = conn.execute(
            query + """
                ORDER BY s.interview_date DESC, r.id DESC
            """
        ).fetchall()

    conn.close()

    return [dict(row) for row in rows]

def add_recommendation_experiment(
    pattern,
    topic,
    recommendation,
    start_date,
    evaluation_days=14,
    notes=""
):
    if not pattern or not pattern.strip():
        raise ValueError("Pattern cannot be empty.")

    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if not recommendation or not recommendation.strip():
        raise ValueError("Recommendation cannot be empty.")

    if evaluation_days <= 0:
        raise ValueError("Evaluation period must be positive.")

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO recommendation_experiments
            (
                pattern,
                topic,
                recommendation,
                start_date,
                evaluation_days,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            pattern.strip(),
            topic.strip(),
            recommendation.strip(),
            str(start_date),
            evaluation_days,
            notes.strip()
        ))

        experiment_id = cursor.lastrowid
        conn.commit()

        return experiment_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_recommendation_experiments():

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT *
            FROM recommendation_experiments
            ORDER BY start_date DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def delete_recommendation_experiment(experiment_id):

    conn = get_connection()

    try:
        cursor = conn.execute("""
            DELETE FROM recommendation_experiments
            WHERE id = ?
        """, (experiment_id,))

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
