from datetime import date
import streamlit as st
import pandas as pd
from services.learning_analytics import (
    get_learning_consistency
)
from ui_helpers import apply_app_styles
from services.mistake_patterns import (
    get_mistake_pattern_summary,
    get_topic_pattern_statistics
)
from services.database_health import run_database_health_check
from services.data_management import (
    get_export_tables,
    export_table_to_csv,
    export_all_tables_to_zip,
    create_database_backup,
    get_database_statistics,
    get_total_record_count,
)
from services.weakness_patterns import (
    get_recurring_weakness_summary
)

from services.pattern_trends import (
    get_pattern_trend_insights
)

from services.mistake_recommendations import (
    get_mistake_learning_insights
)
from services.progress_trends import (
    get_progress_trends
)

from services.topic_mastery import (
    get_topic_mastery_summary
)

from services.practice_recommendations import (
    get_learning_insights
)
from services.practice_plan import generate_practice_plan
from services.recommendation_evaluation import (
    evaluate_all_experiments,
    get_evaluation_summary
)
from database.db import (
    get_all_attempts,
    get_cs_topics,
    get_aptitude_attempts,
    get_interview_responses,
    get_interview_sessions,
    add_recommendation_experiment,
get_recommendation_experiments,
delete_recommendation_experiment
)

from services.readiness import calculate_internship_readiness
from services.revision_insights import get_revision_insights
from database.db import (
    initialize_database,
    add_problem,
    add_attempt,
    get_all_problems,
    get_all_attempts,
    get_revision_tasks,
    add_interview_question,
    get_interview_questions,
    delete_interview_question,
    add_interview_session,
    get_interview_sessions,
    add_interview_response,
    get_interview_responses
)
from services.interview_analytics import (
    get_interview_insights
)
from datetime import date
from database.db import (
    add_aptitude_topic,
    get_aptitude_topics,
    add_aptitude_attempt,
    get_aptitude_attempts,
    delete_aptitude_topic
)

from services.aptitude import get_aptitude_insights
from database.db import (
    add_cs_topic,
    get_cs_topics,
    update_cs_topic,
    delete_cs_topic
)

from services.core_cs import get_core_cs_insights
from services.revision import (
    get_next_interval,
    schedule_first_revision,
    finish_revision,
    get_revision_summary,
    get_revision_dataframe
)
from services.analytics import (
    get_overall_statistics,
    get_topic_statistics,
    get_difficulty_statistics,
    get_mistake_statistics,
    get_independent_statistics
)

from services.weakness import get_topic_weakness


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AlgoMentor",
    page_icon="🎯",
    layout="wide"
)
apply_app_styles()

st.title("🎯 AlgoMentor")
st.caption(
    "Your personal DSA and internship preparation workspace."
)

# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

initialize_database()

problems = get_all_problems()
attempts = get_all_attempts()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🎯 AlgoMentor")
st.sidebar.caption("Your preparation workspace")
st.sidebar.divider()
st.sidebar.subheader("Navigate")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Problem",
        "Record Attempt",
        "Problem History",
        "Revision Scheduler",
        "Revision Insights",
        "Core CS Tracker",
        "Aptitude Tracker",
        "Mock Interview",
        "Internship Readiness",
        "Learning Insights",
        "7-Day Practice Plan",
        "Mistake Intelligence",
        "Recommendation Evaluation",
        "Data Management"
    ]
)


def show_data_management_page():

    import streamlit as st
    import pandas as pd

    st.title("Data Management")
    st.write(
        "Export your preparation data, create database backups, "
        "and monitor database health."
    )

    # --------------------------------------------------
    # 1. DATABASE STATISTICS
    # --------------------------------------------------

    st.header("Database Statistics")

    try:
        statistics = get_database_statistics()
        total_records = get_total_record_count()

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Records",
            total_records
        )

        col2.metric(
            "Total Tables",
            len(statistics)
        )

        stats_df = pd.DataFrame(
            list(statistics.items()),
            columns=["Table", "Records"]
        )

        st.dataframe(
            stats_df,
            use_container_width=True,
            hide_index=True
        )

    except Exception as error:
        st.error(f"Could not load database statistics: {error}")

    # --------------------------------------------------
    # 2. DATABASE HEALTH CHECK
    # --------------------------------------------------

    st.divider()
    st.header("Database Health")

    if st.button("Run Database Health Check"):

        try:
            health = run_database_health_check()

            if health["status"] == "Healthy":
                st.success("Database is healthy!")
            else:
                st.warning("Database issues detected.")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Database Status",
                health["status"]
            )

            col2.metric(
                "Total Records",
                health["total_records"]
            )

            col3.metric(
                "Foreign Key Violations",
                health["foreign_key_violations"]
            )

            st.write(
                "**Integrity Check:**",
                health["integrity"]
            )

            with st.expander("View Table Details"):

                for table_name, count in health["table_counts"].items():
                    st.write(f"**{table_name}:** {count} records")

        except Exception as error:
            st.error(f"Health check failed: {error}")

    # --------------------------------------------------
    # 3. EXPORT INDIVIDUAL TABLES
    # --------------------------------------------------

    st.divider()
    st.header("Export Individual Tables")

    export_tables = get_export_tables()

    selected_table = st.selectbox(
        "Select a table to export",
        export_tables
    )

    if st.button("Prepare CSV Export"):

        try:
            csv_data = export_table_to_csv(selected_table)

            st.download_button(
                label="Download CSV",
                data=csv_data.encode("utf-8-sig"),
                file_name=f"{selected_table}.csv",
                mime="text/csv",
                key="individual_csv_download"
            )

        except Exception as error:
            st.error(f"CSV export failed: {error}")

    # --------------------------------------------------
    # 4. EXPORT ALL TABLES AS ZIP
    # --------------------------------------------------

    st.divider()
    st.header("Export All Data")

    st.write(
        "Download all supported database tables "
        "as individual CSV files inside one ZIP archive."
    )

    if st.button("Prepare Complete Data Export"):

        try:
            zip_data = export_all_tables_to_zip()

            st.download_button(
                label="Download All Data (ZIP)",
                data=zip_data,
                file_name="algomentor_complete_export.zip",
                mime="application/zip",
                key="complete_zip_download"
            )

        except Exception as error:
            st.error(f"ZIP export failed: {error}")

    # --------------------------------------------------
    # 5. SQLITE DATABASE BACKUP
    # --------------------------------------------------

    st.divider()
    st.header("Database Backup")

    st.write(
        "Create a complete SQLite database backup. "
        "This includes your stored preparation records."
    )

    if st.button("Prepare Database Backup"):

        try:
            backup_data = create_database_backup()

            st.download_button(
                label="Download Database Backup",
                data=backup_data,
                file_name="algomentor_backup.db",
                mime="application/x-sqlite3",
                key="database_backup_download"
            )

        except Exception as error:
            st.error(f"Database backup failed: {error}")

    # --------------------------------------------------
    # 6. DATA QUALITY AUDIT (DAY 19)
    # --------------------------------------------------

    st.divider()
    st.header("Data Quality Audit")
    st.write(
        "Run read-only checks for incomplete records, inconsistent outcomes, "
        "database integrity, and foreign-key relationships."
    )

    if st.button("Run Data Quality Audit"):
        try:
            from services.data_quality import run_data_quality_check

            quality = run_data_quality_check()

            if quality["status"] == "Healthy":
                st.success("Data quality check passed. No issues were found.")
            elif quality["status"] == "Warnings":
                st.warning("The database is usable, but some records need review.")
            else:
                st.error("Data quality issues were detected. Review the results below.")

            metric_columns = st.columns(3)
            metric_columns[0].metric("Checks passed", quality["passed_checks"])
            metric_columns[1].metric("Warnings", quality["warning_count"])
            metric_columns[2].metric("Errors", quality["error_count"])

            quality_df = pd.DataFrame(quality["checks"])
            st.dataframe(
                quality_df[["name", "issue_count", "severity", "details", "passed"]],
                use_container_width=True,
                hide_index=True,
            )
        except Exception as error:
            st.error(f"Data quality audit failed: {error}")

    # --------------------------------------------------
    # 7. SAFETY INFORMATION
    # --------------------------------------------------

    st.divider()
    st.subheader("Data Safety")

    st.info(
        "Regularly download your database backup to keep a "
        "separate copy of your preparation history. "
        "CSV exports are useful for spreadsheet analysis, "
        "while SQLite backups preserve the database structure."
    )



# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    from ui_helpers import page_header, section_heading, empty_state

    page_header(
        "Your Preparation Dashboard",
        "A quick overview of your DSA practice and learning progress.",
        icon="🎯",
    )

    stats = get_overall_statistics(attempts, problems)
    total_attempts = stats["total_attempts"]
    solved_attempts = sum(1 for item in attempts if item.get("solved") == 1)
    known_outcomes = sum(1 for item in attempts if item.get("solved") in (0, 1))
    solve_rate = (solved_attempts / known_outcomes * 100) if known_outcomes else 0
    unique_topics = len({item.get("topic") for item in attempts if item.get("topic")})

    metric_columns = st.columns(4)
    metric_columns[0].metric("Problems", stats["total_problems"])
    metric_columns[1].metric("Attempts", total_attempts)
    metric_columns[2].metric("Independent rate", f"{stats['independent_rate']:.1f}%")
    metric_columns[3].metric("Average time", f"{stats['average_time']:.1f} min")

    extra_columns = st.columns(3)
    extra_columns[0].metric("Known-outcome solve rate", f"{solve_rate:.1f}%")
    extra_columns[1].metric("Solved attempts", solved_attempts)
    extra_columns[2].metric("Topics practiced", unique_topics)

    st.divider()

    if not problems and not attempts:
        empty_state(
            "Your dashboard is ready. Add your first coding problem to start tracking progress.",
            "Start with Add Problem, then use Record Attempt after practicing.",
        )
    elif not attempts:
        empty_state(
            "You have added problems, but no attempts have been recorded yet.",
            "Record your first attempt to unlock topic and performance analytics.",
        )
    else:
        left, right = st.columns([1.15, 0.85], gap="large")

        with left:
            section_heading("Topic-wise practice", "See where your practice time is going.")
            topic_stats = get_topic_statistics(attempts)
            if not topic_stats.empty:
                st.bar_chart(topic_stats, x="topic", y="total_attempts")
                with st.expander("View topic statistics"):
                    st.dataframe(topic_stats.round(2), use_container_width=True, hide_index=True)
            else:
                empty_state("Topic statistics will appear after you record attempts.")

        with right:
            section_heading("Solve outcomes", "Only attempts with a recorded outcome are included.")
            outcome_counts = pd.DataFrame([
                {"Outcome": "Solved", "Count": solved_attempts},
                {"Outcome": "Not solved", "Count": sum(1 for item in attempts if item.get("solved") == 0)},
                {"Outcome": "Unknown", "Count": sum(1 for item in attempts if item.get("solved") is None)},
            ])
            st.bar_chart(outcome_counts, x="Outcome", y="Count")

        st.divider()
        left, right = st.columns(2, gap="large")

        with left:
            section_heading("Difficulty analysis")
            difficulty_stats = get_difficulty_statistics(attempts)
            if not difficulty_stats.empty:
                st.bar_chart(difficulty_stats, x="difficulty", y="average_time")
                with st.expander("View difficulty statistics"):
                    st.dataframe(difficulty_stats.round(2), use_container_width=True, hide_index=True)
            else:
                empty_state("Difficulty analysis is not available yet.")

        with right:
            section_heading("Mistake distribution")
            mistake_stats = get_mistake_statistics(attempts)
            if not mistake_stats.empty:
                st.bar_chart(mistake_stats, x="mistake", y="count")
                with st.expander("View mistake counts"):
                    st.dataframe(mistake_stats, use_container_width=True, hide_index=True)
            else:
                st.success("No mistakes have been recorded in the current attempt history.")

        st.divider()
        section_heading("Independent vs assisted practice")
        independent_stats = get_independent_statistics(attempts)
        if not independent_stats.empty:
            st.bar_chart(independent_stats, x="attempt_type", y="count")

        st.divider()
        section_heading("Algorithmic weakness overview", "Heuristic signals based on mistakes, assistance, and known unsuccessful outcomes.")
        weakness_df = get_topic_weakness(attempts)
        if weakness_df.empty:
            empty_state("Record more attempts to identify topics that may need attention.")
        else:
            st.dataframe(weakness_df, use_container_width=True, hide_index=True)
            scored_topics = weakness_df.dropna(subset=["weakness_score"])
            if not scored_topics.empty:
                highest = scored_topics.iloc[0]
                st.warning(
                    f"Highest-priority topic: {highest['topic']} "
                    f"(weakness score: {highest['weakness_score']}/100)."
                )
            else:
                st.caption("A topic needs at least three attempts before it receives a weakness score.")

    st.caption("Preparation metrics describe recorded practice; they are not predictions of interview or hiring outcomes.")


if page == "Revision Scheduler":

    st.header("Adaptive Revision Scheduler")

    st.write(
        "Revise problems at adaptive intervals based on "
        "how confidently you solve them."
    )

    problems = get_all_problems()

    # -----------------------------------------
    # Schedule the first revision
    # -----------------------------------------

    st.subheader("Schedule a Problem")

    if not problems:

        st.info("Add a problem before scheduling a revision.")

    else:

        problem_options = {
            f"{p['title']} ({p['topic']}) - {p['platform']}": p["id"]
            for p in problems
        }

        with st.form("schedule_revision_form"):

            selected_problem = st.selectbox(
                "Select a problem",
                list(problem_options.keys())
            )

            schedule_button = st.form_submit_button(
                "Schedule First Revision"
            )

            if schedule_button:

                problem_id = problem_options[selected_problem]

                task_id = schedule_first_revision(problem_id)

                if task_id is None:
                    st.warning(
                        "This problem already has a pending revision."
                    )
                else:
                    st.success(
                        "First revision scheduled for tomorrow!"
                    )

    st.divider()

    # -----------------------------------------
    # Retrieve revision summary
    # -----------------------------------------

    summary = get_revision_summary()

    # -----------------------------------------
    # Revision metrics
    # -----------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Overdue",
        len(summary["overdue"])
    )

    col2.metric(
        "Due Today",
        len(summary["today"])
    )

    col3.metric(
        "Upcoming",
        len(summary["upcoming"])
    )

    col4.metric(
        "Completed",
        len(summary["completed"])
    )

    st.divider()

    # -----------------------------------------
    # Helper to display and complete tasks
    # -----------------------------------------

    def display_revision_tasks(tasks, section_name):

        st.subheader(section_name)

        if not tasks:
            st.info("No revisions in this section.")
            return

        for task in tasks:

            with st.container(border=True):

                st.markdown(f"**{task['title']}**")

                st.write(
                    f"Topic: {task['topic']} | "
                    f"Difficulty: {task['difficulty']}"
                )

                st.write(
                    f"Platform: {task['platform']}"
                )

                st.write(
                    f"Scheduled date: {task['scheduled_date']}"
                )

                st.write(
                    f"Current interval: "
                    f"{task['interval_days']} days"
                )

                if task.get("url"):
                    st.link_button(
                        "Open Problem",
                        task["url"]
                    )

                with st.form(
                    f"complete_revision_{task['id']}"
                ):

                    result = st.selectbox(
                        "How did you perform?",
                        [
                            "Solved independently",
                            "Solved with help",
                            "Could not solve"
                        ],
                        key=f"result_{task['id']}"
                    )

                    submitted = st.form_submit_button(
                        "Complete Revision"
                    )

                    if submitted:

                        result_mapping = {
                            "Solved independently": "independent",
                            "Solved with help": "assisted",
                            "Could not solve": "not_solved"
                        }

                        outcome = result_mapping[result]

                        try:

                            next_task = finish_revision(
                                task["id"],
                                outcome
                            )

                            st.success(
                                f"Revision completed! "
                                f"Next revision in "
                                f"{next_task['next_interval']} days."
                            )

                            st.rerun()

                        except ValueError as error:

                            st.error(str(error))

    # -----------------------------------------
    # Display overdue revisions
    # -----------------------------------------

    display_revision_tasks(
        summary["overdue"],
        "Overdue Revisions"
    )

    st.divider()

    # -----------------------------------------
    # Display today's revisions
    # -----------------------------------------

    display_revision_tasks(
        summary["today"],
        "Today's Revisions"
    )

    st.divider()

    # -----------------------------------------
    # Display upcoming revisions
    # -----------------------------------------

    display_revision_tasks(
        summary["upcoming"],
        "Upcoming Revisions"
    )

    st.divider()

    # -----------------------------------------
    # Revision history
    # -----------------------------------------

    st.subheader("Revision History")

    revision_df = get_revision_dataframe()

    if revision_df.empty:

        st.info("Your revision history will appear here.")

    else:

        completed_df = revision_df[
            revision_df["status"] == "completed"
        ]

        if completed_df.empty:
            st.info("No completed revisions yet.")
        else:
            st.dataframe(
                completed_df[
                    [
                        "title",
                        "topic",
                        "scheduled_date",
                        "interval_days",
                        "completed_at",
                        "result"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )


if page == "Revision Insights":

    st.header("Revision Intelligence")

    st.write(
        "Understand your revision performance, identify "
        "recurring difficulties, and decide what to study next."
    )

    tasks = get_revision_tasks()

    insights = get_revision_insights(tasks)

    overall = insights["overall"]

    # -----------------------------------------
    # Overall performance
    # -----------------------------------------

    st.subheader("Overall Revision Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Completed Revisions",
        overall["total_revisions"]
    )

    col2.metric(
        "Success Rate",
        f'{overall["success_rate"]:.1f}%'
    )

    col3.metric(
        "Independent Rate",
        f'{overall["independent_rate"]:.1f}%'
    )

    col4.metric(
        "Problems Revised",
        overall["unique_problems"]
    )

    st.divider()

    # -----------------------------------------
    # Revision result distribution
    # -----------------------------------------

    st.subheader("Revision Result Distribution")

    if overall["total_revisions"] == 0:

        st.info(
            "Complete some revisions to see your performance."
        )

    else:

        result_data = {
            "Result": [
                "Independent",
                "Assisted",
                "Not Solved"
            ],
            "Count": [
                overall["independent"],
                overall["assisted"],
                overall["not_solved"]
            ]
        }

        import pandas as pd

        result_df = pd.DataFrame(result_data)

        st.bar_chart(
            result_df,
            x="Result",
            y="Count"
        )

    st.divider()

    # -----------------------------------------
    # Topic-wise revision performance
    # -----------------------------------------

    st.subheader("Topic-wise Revision Performance")

    topic_df = insights["topics"]

    if topic_df.empty:

        st.info("No completed revision data available.")

    else:

        st.dataframe(
            topic_df,
            use_container_width=True,
            hide_index=True
        )

        st.write("Success rate by topic")

        st.bar_chart(
            topic_df,
            x="topic",
            y="success_rate"
        )

    st.divider()

    # -----------------------------------------
    # Problem-wise performance
    # -----------------------------------------

    st.subheader("Problem-wise Performance")

    problem_df = insights["problems"]

    if problem_df.empty:

        st.info("No completed problem revisions available.")

    else:

        st.dataframe(
            problem_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # -----------------------------------------
    # Recurring struggles
    # -----------------------------------------

    st.subheader("Recurring Difficulties")

    struggles_df = insights["struggles"]

    if struggles_df.empty:

        st.success(
            "No recurring difficulties detected from "
            "your recorded revision history."
        )

    else:

        st.warning(
            "These problems have repeatedly required "
            "assistance, resulted in unsuccessful revisions, "
            "or returned to short revision intervals."
        )

        st.dataframe(
            struggles_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # -----------------------------------------
    # Recommendations
    # -----------------------------------------

    st.subheader("Recommended Actions")

    recommendations = insights["recommendations"]

    if not recommendations:

        st.info(
            "Complete more revisions to generate "
            "personalised recommendations."
        )

    else:

        for index, recommendation in enumerate(
            recommendations,
            start=1
        ):

            with st.container(border=True):

                st.markdown(
                    f"**{index}. {recommendation['name']}**"
                )

                st.caption(
                    f"{recommendation['category']} | "
                    f"Priority: {recommendation['priority']}"
                )

                st.write(recommendation["reason"])

                st.info(
                    f"Suggested action: "
                    f"{recommendation['action']}"
                )
if page == "Core CS Tracker":

    st.header("Core Computer Science Preparation")
    st.write(
        "Track your OS, DBMS, Computer Networks, "
        "and OOP preparation."
    )

    topics = get_cs_topics()
    insights = get_core_cs_insights(topics)

    stats = insights["overall"]

    # -------------------------------
    # OVERALL METRICS
    # -------------------------------

    st.subheader("Preparation Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Topics",
        stats["total_topics"]
    )

    col2.metric(
        "Completed",
        stats["completed"]
    )

    col3.metric(
        "Completion Rate",
        f'{stats["completion_rate"]:.1f}%'
    )

    col4.metric(
        "Average Confidence",
        f'{stats["average_confidence"]:.1f}/5'
    )

    st.divider()

    # -------------------------------
    # SUBJECT-WISE ANALYTICS
    # -------------------------------

    st.subheader("Subject-wise Progress")

    subject_stats = insights["subjects"]

    if not subject_stats.empty:
        st.dataframe(
            subject_stats,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            subject_stats.set_index("subject")[
                "completion_rate"
            ]
        )
    else:
        st.info(
            "Add some topics to see subject-wise analytics."
        )

    st.divider()

    # -------------------------------
    # ADD NEW TOPIC
    # -------------------------------

    st.subheader("Add a New Topic")

    with st.form("add_cs_topic_form"):

        subject = st.selectbox(
            "Subject",
            [
                "OS",
                "DBMS",
                "Computer Networks",
                "OOP"
            ]
        )

        topic_name = st.text_input(
            "Topic Name",
            placeholder="Example: CPU Scheduling"
        )

        status = st.selectbox(
            "Preparation Status",
            [
                "Not Started",
                "In Progress",
                "Completed"
            ]
        )

        confidence = st.slider(
            "Confidence Level",
            min_value=1,
            max_value=5,
            value=3,
            help="1 = Very weak, 5 = Very confident"
        )

        notes = st.text_area(
            "Notes",
            placeholder="Add concepts to revise, doubts, or interview questions."
        )

        last_revised = st.date_input(
            "Last Revised",
            value=date.today()
        )

        submitted = st.form_submit_button(
            "Add Topic",
            use_container_width=True
        )

        if submitted:

            if not topic_name.strip():
                st.error("Please enter a topic name.")

            else:
                try:
                    add_cs_topic(
                        subject=subject,
                        topic=topic_name,
                        status=status,
                        confidence=confidence,
                        notes=notes,
                        last_revised=last_revised.isoformat()
                    )

                    st.success("Topic added successfully!")
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

    st.divider()

    # -------------------------------
    # UPDATE EXISTING TOPIC
    # -------------------------------

    st.subheader("Update Topic Progress")

    if topics:

        topic_options = {
            f'{item["subject"]} — {item["topic"]} '
            f'(ID: {item["id"]})': item
            for item in topics
        }

        selected_label = st.selectbox(
            "Select a topic to update",
            list(topic_options.keys())
        )

        selected_topic = topic_options[selected_label]

        current_status = selected_topic["status"]
        current_confidence = selected_topic["confidence"]
        current_notes = selected_topic["notes"] or ""

        current_date = selected_topic["last_revised"]

        if current_date:
            default_date = date.fromisoformat(
                str(current_date)
            )
        else:
            default_date = date.today()

        with st.form("update_cs_topic_form"):

            st.write(
                f'**Subject:** {selected_topic["subject"]}'
            )

            st.write(
                f'**Topic:** {selected_topic["topic"]}'
            )

            updated_status = st.selectbox(
                "Update Status",
                [
                    "Not Started",
                    "In Progress",
                    "Completed"
                ],
                index=[
                    "Not Started",
                    "In Progress",
                    "Completed"
                ].index(current_status)
            )

            updated_confidence = st.slider(
                "Update Confidence",
                min_value=1,
                max_value=5,
                value=current_confidence
            )

            updated_notes = st.text_area(
                "Update Notes",
                value=current_notes
            )

            updated_date = st.date_input(
                "Last Revised Date",
                value=default_date
            )

            update_submitted = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            if update_submitted:

                update_cs_topic(
                    topic_id=selected_topic["id"],
                    status=updated_status,
                    confidence=updated_confidence,
                    notes=updated_notes,
                    last_revised=updated_date.isoformat()
                )

                st.success("Topic updated successfully!")
                st.rerun()

        if st.button(
            "Delete Selected Topic",
            type="secondary"
        ):
            delete_cs_topic(selected_topic["id"])
            st.success("Topic deleted.")
            st.rerun()

    else:
        st.info(
            "Add your first topic to start tracking progress."
        )

    st.divider()

    # -------------------------------
    # TOPICS NEEDING ATTENTION
    # -------------------------------

    st.subheader("Topics Needing Attention")

    attention = insights["attention"]

    if not attention.empty:

        st.dataframe(
            attention[
                [
                    "subject",
                    "topic",
                    "status",
                    "confidence",
                    "priority"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success(
            "No topics currently need attention."
        )

    st.divider()

    # -------------------------------
    # COMPLETE TOPIC LIST
    # -------------------------------

    st.subheader("All Tracked Topics")

    if topics:

        import pandas as pd

        topic_df = pd.DataFrame(topics)

        st.dataframe(
            topic_df[
                [
                    "subject",
                    "topic",
                    "status",
                    "confidence",
                    "notes",
                    "last_revised"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Your topic list is currently empty.")
if page == "Aptitude Tracker":

    st.header("Aptitude Preparation Tracker")

    st.write(
        "Track your quantitative aptitude, logical reasoning, "
        "and verbal ability practice."
    )

    topics = get_aptitude_topics()
    attempts = get_aptitude_attempts()

    insights = get_aptitude_insights(attempts)

    stats = insights["overall"]

    # =================================
    # OVERALL METRICS
    # =================================

    st.subheader("Overall Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Practice Sessions",
        stats["total_sessions"]
    )

    col2.metric(
        "Questions Practised",
        stats["total_questions"]
    )

    col3.metric(
        "Overall Accuracy",
        f'{stats["accuracy"]:.1f}%'
    )

    col4.metric(
        "Avg. Time / Question",
        f'{stats["average_time_per_question"]:.2f} min'
    )

    st.divider()

    # =================================
    # ADD APTITUDE TOPIC
    # =================================

    st.subheader("Add an Aptitude Topic")

    with st.form("add_aptitude_topic_form"):

        section = st.selectbox(
            "Select Section",
            [
                "Quantitative Aptitude",
                "Logical Reasoning",
                "Verbal Ability"
            ]
        )

        topic_name = st.text_input(
            "Topic Name",
            placeholder="Example: Time and Work"
        )

        topic_submitted = st.form_submit_button(
            "Add Topic",
            use_container_width=True
        )

        if topic_submitted:

            if not topic_name.strip():

                st.error("Please enter a topic name.")

            else:

                try:

                    add_aptitude_topic(
                        section,
                        topic_name
                    )

                    st.success("Topic added successfully!")
                    st.rerun()

                except ValueError as error:

                    st.error(str(error))

    st.divider()

    # =================================
    # RECORD PRACTICE SESSION
    # =================================

    st.subheader("Record Practice Session")

    if topics:

        topic_options = {
            f'{item["section"]} — {item["topic"]} '
            f'(ID: {item["id"]})': item["id"]
            for item in topics
        }

        with st.form("aptitude_attempt_form"):

            selected_topic = st.selectbox(
                "Select Topic",
                list(topic_options.keys())
            )

            total_questions = st.number_input(
                "Total Questions Attempted",
                min_value=1,
                max_value=10000,
                value=10,
                step=1
            )

            correct_answers = st.number_input(
                "Correct Answers",
                min_value=0,
                max_value=int(total_questions),
                value=8,
                step=1
            )

            time_taken = st.number_input(
                "Time Taken (minutes)",
                min_value=0.1,
                max_value=10000.0,
                value=15.0,
                step=0.5
            )

            practiced_at = st.date_input(
                "Practice Date",
                value=date.today()
            )

            notes = st.text_area(
                "Practice Notes",
                placeholder=(
                    "Which questions were difficult? "
                    "What mistakes did you make?"
                )
            )

            attempt_submitted = st.form_submit_button(
                "Save Practice Session",
                use_container_width=True
            )

            if attempt_submitted:

                try:

                    add_aptitude_attempt(
                        topic_id=topic_options[selected_topic],
                        total_questions=int(total_questions),
                        correct_answers=int(correct_answers),
                        time_taken=float(time_taken),
                        notes=notes,
                        practiced_at=practiced_at.isoformat()
                    )

                    st.success(
                        "Practice session saved successfully!"
                    )

                    st.rerun()

                except ValueError as error:

                    st.error(str(error))

    else:

        st.info(
            "Add an aptitude topic before recording a practice session."
        )

    st.divider()

    # =================================
    # SECTION-WISE PERFORMANCE
    # =================================

    st.subheader("Section-wise Performance")

    section_stats = insights["sections"]

    if not section_stats.empty:

        st.dataframe(
            section_stats,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            section_stats.set_index("section")["accuracy"]
        )

    else:

        st.info(
            "Record practice sessions to see section-wise performance."
        )

    st.divider()

    # =================================
    # TOPIC-WISE PERFORMANCE
    # =================================

    st.subheader("Topic-wise Performance")

    topic_stats = insights["topics"]

    if not topic_stats.empty:

        st.dataframe(
            topic_stats,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            topic_stats.set_index("topic")["accuracy"]
        )

    else:

        st.info(
            "No topic performance data available yet."
        )

    st.divider()

    # =================================
    # TOPICS NEEDING ATTENTION
    # =================================

    st.subheader("Topics Needing Attention")

    attention = insights["attention"]

    if not attention.empty:

        st.dataframe(
            attention[
                [
                    "section",
                    "topic",
                    "sessions",
                    "total_questions",
                    "accuracy",
                    "priority"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No practised topics currently fall below 70% accuracy."
        )

    st.divider()

    # =================================
    # PRACTICE HISTORY
    # =================================

    st.subheader("Practice History")

    if attempts:

        import pandas as pd

        history_df = pd.DataFrame(attempts)

        history_df["accuracy"] = (
            history_df["correct_answers"]
            / history_df["total_questions"]
            * 100
        ).round(2)

        st.dataframe(
            history_df[
                [
                    "practiced_at",
                    "section",
                    "topic",
                    "total_questions",
                    "correct_answers",
                    "accuracy",
                    "time_taken",
                    "notes"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Your practice history will appear here."
        )

    st.divider()

    # =================================
    # MANAGE TOPICS
    # =================================

    st.subheader("Manage Aptitude Topics")

    if topics:

        topic_options = {
            f'{item["section"]} — {item["topic"]} '
            f'(ID: {item["id"]})': item["id"]
            for item in topics
        }

        selected_to_delete = st.selectbox(
            "Select a topic to delete",
            list(topic_options.keys()),
            key="delete_aptitude_topic"
        )

        st.warning(
            "Deleting a topic also deletes all its associated practice sessions."
        )

        if st.button(
            "Delete Topic",
            type="secondary"
        ):

            deleted = delete_aptitude_topic(
                topic_options[selected_to_delete]
            )

            if deleted:

                st.success("Topic deleted successfully.")
                st.rerun()

            else:

                st.error("Topic could not be deleted.")

    else:

        st.info("No aptitude topics have been added yet.")

# ==========================================
# MOCK INTERVIEW MODULE
# ==========================================

if page == "Mock Interview":

    st.title("Mock Interview Preparation")
    st.caption(
        "Practise interviews, evaluate your answers "
        "and track your improvement."
    )

    interview_tab1, interview_tab2, interview_tab3, interview_tab4 = (
        st.tabs([
            "Question Bank",
            "Create Interview",
            "Record Answers",
            "Performance Dashboard"
        ])
    )

    # ======================================
    # TAB 1: QUESTION BANK
    # ======================================

    with interview_tab1:

        st.header("Interview Question Bank")

        st.write(
            "Create your own collection of DSA, Core CS "
            "and Behavioural interview questions."
        )

        with st.form("add_interview_question_form"):

            category = st.selectbox(
                "Interview Category",
                ["DSA", "Core CS", "Behavioural"]
            )

            subject = ""

            if category == "Core CS":
                subject = st.selectbox(
                    "Core CS Subject",
                    ["OS", "DBMS", "Computer Networks", "OOP"]
                )

            elif category == "DSA":
                subject = st.selectbox(
                    "DSA Area",
                    [
                        "Arrays",
                        "Strings",
                        "Linked Lists",
                        "Stacks and Queues",
                        "Trees",
                        "Graphs",
                        "Dynamic Programming",
                        "Greedy",
                        "Backtracking",
                        "Binary Search",
                        "Other"
                    ]
                )

            else:
                subject = "Behavioural"

            topic = st.text_input(
                "Specific Topic",
                placeholder="Example: Sliding Window"
            )

            question = st.text_area(
                "Interview Question",
                placeholder="Enter your interview question..."
            )

            difficulty = st.selectbox(
                "Difficulty",
                ["Easy", "Medium", "Hard", "Not Applicable"]
            )

            add_question_button = st.form_submit_button(
                "Add Question",
                use_container_width=True
            )

            if add_question_button:

                if not topic.strip() or not question.strip():
                    st.error(
                        "Please enter both a topic and a question."
                    )

                else:
                    try:
                        question_id = add_interview_question(
                            category,
                            subject,
                            topic,
                            question,
                            difficulty
                        )

                        st.success(
                            f"Question added successfully! ID: {question_id}"
                        )

                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not add question: {e}")

        st.divider()

        st.subheader("Saved Questions")

        questions = get_interview_questions()

        if not questions:

            st.info("Your question bank is currently empty.")

        else:

            selected_category = st.selectbox(
                "Filter by category",
                ["All", "DSA", "Core CS", "Behavioural"],
                key="question_filter"
            )

            filtered_questions = questions

            if selected_category != "All":
                filtered_questions = [
                    q for q in questions
                    if q["category"] == selected_category
                ]

            st.metric(
                "Questions in selected category",
                len(filtered_questions)
            )

            for q in filtered_questions:

                with st.expander(
                    f'{q["category"]} | {q["topic"]} | {q["difficulty"]}'
                ):

                    st.write(f'**Question ID:** {q["id"]}')
                    st.write(f'**Subject:** {q["subject"]}')
                    st.write(q["question"])

                    if st.button(
                        "Delete Question",
                        key=f'delete_question_{q["id"]}'
                    ):

                        try:
                            delete_interview_question(q["id"])

                            st.success("Question deleted.")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Could not delete question: {e}")

    # ======================================
    # TAB 2: CREATE INTERVIEW SESSION
    # ======================================

    with interview_tab2:

        st.header("Create Mock Interview")

        st.write(
            "Create a session before recording individual answers."
        )

        with st.form("create_interview_session_form"):

            session_type = st.selectbox(
                "Interview Type",
                ["DSA", "Core CS", "Behavioural", "Mixed"]
            )

            interview_date = st.date_input(
                "Interview Date",
                value=date.today()
            )

            duration = st.number_input(
                "Duration (minutes)",
                min_value=1,
                max_value=300,
                value=45,
                step=5
            )

            overall_rating = st.slider(
                "Overall Interview Rating",
                min_value=1,
                max_value=5,
                value=3
            )

            session_notes = st.text_area(
                "Session Notes",
                placeholder=(
                    "What went well? What could you improve?"
                )
            )

            create_session_button = st.form_submit_button(
                "Create Interview Session",
                use_container_width=True
            )

            if create_session_button:

                try:
                    session_id = add_interview_session(
                        session_type=session_type,
                        duration_minutes=duration,
                        overall_rating=overall_rating,
                        notes=session_notes,
                        interview_date=interview_date.isoformat()
                    )

                    st.success(
                        f"Interview session #{session_id} created!"
                    )

                    st.rerun()

                except Exception as e:
                    st.error(f"Could not create session: {e}")

        st.divider()

        st.subheader("Interview Session History")

        sessions = get_interview_sessions()

        if not sessions:

            st.info("No interview sessions recorded yet.")

        else:

            for session in sessions:

                with st.expander(
                    f'#{session["id"]} | {session["session_type"]} | '
                    f'{session["interview_date"]}'
                ):

                    st.write(
                        f'**Duration:** {session["duration_minutes"]} minutes'
                    )

                    st.write(
                        f'**Overall Rating:** '
                        f'{session["overall_rating"]}/5'
                    )

                    st.write(
                        f'**Questions Attempted:** '
                        f'{session["questions_attempted"]}'
                    )

                    st.write(
                        f'**Notes:** {session["notes"]}'
                    )

    # ======================================
    # TAB 3: RECORD INTERVIEW ANSWERS
    # ======================================

    with interview_tab3:

        st.header("Record Interview Answers")

        sessions = get_interview_sessions()
        questions = get_interview_questions()

        if not sessions:

            st.warning(
                "Create an interview session before recording answers."
            )

        elif not questions:

            st.warning(
                "Add some questions to your question bank first."
            )

        else:

            session_options = {
                (
                    f'#{s["id"]} | {s["session_type"]} | '
                    f'{s["interview_date"]}'
                ): s["id"]
                for s in sessions
            }

            question_options = {
                (
                    f'#{q["id"]} | {q["category"]} | '
                    f'{q["topic"]} | {q["question"][:65]}'
                ): q["id"]
                for q in questions
            }

            with st.form("record_interview_response_form"):

                selected_session = st.selectbox(
                    "Select Interview Session",
                    list(session_options.keys())
                )

                selected_question = st.selectbox(
                    "Select Interview Question",
                    list(question_options.keys())
                )

                answer_notes = st.text_area(
                    "Your Answer / Approach",
                    placeholder=(
                        "Write down the main points of your answer, "
                        "approach, explanation or mistakes."
                    )
                )

                self_rating = st.slider(
                    "How well did you answer?",
                    min_value=1,
                    max_value=5,
                    value=3
                )

                outcome = st.selectbox(
                    "Answer Evaluation",
                    ["Strong", "Partial", "Needs Work"]
                )

                needs_revisit = st.checkbox(
                    "Add this question to my revision list",
                    value=(outcome != "Strong")
                )

                save_response_button = st.form_submit_button(
                    "Save Interview Answer",
                    use_container_width=True
                )

                if save_response_button:

                    session_id = session_options[selected_session]
                    question_id = question_options[selected_question]

                    try:

                        add_interview_response(
                            session_id=session_id,
                            question_id=question_id,
                            answer_notes=answer_notes,
                            self_rating=self_rating,
                            outcome=outcome,
                            needs_revisit=needs_revisit
                        )

                        st.success(
                            "Interview answer recorded successfully!"
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            "Could not record this answer. "
                            "Check whether this question has already "
                            "been recorded in the selected session."
                        )

        st.divider()

        st.subheader("Recent Interview Responses")

        responses = get_interview_responses()

        if not responses:

            st.info("No interview answers recorded yet.")

        else:

            for response in responses[:20]:

                with st.expander(
                    f'{response["category"]} | '
                    f'{response["topic"]} | '
                    f'{response["outcome"]}'
                ):

                    st.write(f'**Question:** {response["question"]}')

                    st.write(
                        f'**Session:** #{response["session_id"]}'
                    )

                    st.write(
                        f'**Self Rating:** '
                        f'{response["self_rating"]}/5'
                    )

                    st.write(
                        f'**Outcome:** {response["outcome"]}'
                    )

                    st.write(
                        f'**Answer Notes:** {response["answer_notes"]}'
                    )

                    if response["needs_revisit"]:
                        st.warning("This question needs revision.")
                    else:
                        st.success("No further revision currently marked.")

    # ======================================
    # TAB 4: PERFORMANCE DASHBOARD
    # ======================================

    with interview_tab4:

        st.header("Interview Performance Dashboard")

        responses = get_interview_responses()
        sessions = get_interview_sessions()

        insights = get_interview_insights(
            responses,
            sessions
        )

        stats = insights["overall"]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Interview Sessions",
            stats["total_sessions"]
        )

        col2.metric(
            "Questions Attempted",
            stats["total_questions"]
        )

        col3.metric(
            "Average Answer Rating",
            f'{stats["average_answer_rating"]}/5'
        )

        col4.metric(
            "Questions to Revisit",
            stats["revisit_questions"]
        )

        st.divider()

        if not responses:

            st.info(
                "Record interview answers to generate performance analytics."
            )

        else:

            st.subheader("Answer Outcome Distribution")

            outcome_data = pd.DataFrame({
                "Outcome": [
                    "Strong",
                    "Partial",
                    "Needs Work"
                ],
                "Count": [
                    stats["strong_answers"],
                    stats["partial_answers"],
                    stats["needs_work_answers"]
                ]
            })

            st.bar_chart(
                outcome_data,
                x="Outcome",
                y="Count"
            )

            st.divider()

            st.subheader("Category-wise Performance")

            category_stats = insights["categories"]

            st.dataframe(
                category_stats,
                use_container_width=True,
                hide_index=True
            )

            st.bar_chart(
                category_stats,
                x="category",
                y="average_rating"
            )

            st.divider()

            st.subheader("Question-wise Performance")

            question_stats = insights["questions"]

            st.dataframe(
                question_stats[
                    [
                        "question",
                        "category",
                        "topic",
                        "total_attempts",
                        "average_rating",
                        "latest_outcome",
                        "needs_revisit"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Questions to Revisit")

            revisit_stats = insights["revisit"]

            if revisit_stats.empty:

                st.success(
                    "No questions are currently marked for revision."
                )

            else:

                st.warning(
                    f"{len(revisit_stats)} questions need further practice."
                )

                st.dataframe(
                    revisit_stats[
                        [
                            "question",
                            "category",
                            "topic",
                            "average_rating",
                            "latest_outcome"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

        st.divider()

        st.subheader("Session History")

        if sessions:

            session_df = pd.DataFrame(sessions)

            st.dataframe(
                session_df[
                    [
                        "interview_date",
                        "session_type",
                        "duration_minutes",
                        "overall_rating",
                        "questions_attempted"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.line_chart(
                session_df.sort_values(
                    by=["interview_date", "id"]
                ),
                x="interview_date",
                y="overall_rating"
            )

        else:

            st.info("No interview sessions available.")

elif page == "Internship Readiness":

    st.title("Internship Readiness Engine")

    st.caption(
        "A combined view of your DSA, Core CS, aptitude "
        "and mock interview preparation."
    )

    # ------------------------------------------------
    # 1. FETCH DATA
    # ------------------------------------------------

    attempts = get_all_attempts()
    cs_topics = get_cs_topics()
    aptitude_attempts = get_aptitude_attempts()
    interview_responses = get_interview_responses()
    interview_sessions = get_interview_sessions()

    # ------------------------------------------------
    # 2. CALCULATE READINESS
    # ------------------------------------------------

    result = calculate_internship_readiness(
        attempts=attempts,
        cs_topics=cs_topics,
        aptitude_attempts=aptitude_attempts,
        interview_responses=interview_responses
    )

    overall_score = result["overall_score"]
    domains = result["domains"]

    st.divider()

    # ------------------------------------------------
    # 3. OVERALL READINESS
    # ------------------------------------------------

    st.subheader("Overall Internship Preparation")

    if overall_score is None:

        st.info(
            "You haven't recorded enough preparation data yet. "
            "Start using the individual trackers to generate "
            "your readiness score."
        )

    else:

        col1, col2 = st.columns([1, 2])

        with col1:

            st.metric(
                "Preparation Score",
                f"{overall_score}/100"
            )

            st.write(
                f"**Status:** {result['overall_status']}"
            )

        with col2:

            st.write("Overall preparation progress")

            st.progress(
                int(round(overall_score))
            )

            st.caption(
                f"{result['available_weight']}% of the total "
                "domain weight currently has recorded data."
            )

    st.divider()

    # ------------------------------------------------
    # 4. DOMAIN-WISE SCORES
    # ------------------------------------------------

    st.subheader("Domain-wise Performance")

    domain_names = list(domains.keys())

    columns = st.columns(4)

    for index, domain in enumerate(domain_names):

        data = domains[domain]

        with columns[index]:

            st.markdown(f"**{domain}**")

            if data["score"] is None:

                st.metric(
                    "Score",
                    "Not Started"
                )

            else:

                st.metric(
                    "Score",
                    f"{data['score']}/100"
                )

                st.progress(
                    int(round(data["score"]))
                )

            st.caption(data["status"])

    st.divider()

    # ------------------------------------------------
    # 5. PERFORMANCE COMPARISON
    # ------------------------------------------------

    st.subheader("Preparation Area Comparison")

    chart_data = pd.DataFrame([
        {
            "Preparation Area": domain,
            "Score": data["score"]
        }
        for domain, data in domains.items()
        if data["score"] is not None
    ])

    if chart_data.empty:

        st.info(
            "No performance data available for comparison yet."
        )

    else:

        chart_data = chart_data.set_index(
            "Preparation Area"
        )

        st.bar_chart(
            chart_data,
            y="Score",
            y_label="Score out of 100"
        )

    st.divider()

    # ------------------------------------------------
    # 6. WEAKEST AREA
    # ------------------------------------------------

    st.subheader("Area Requiring Most Attention")

    available_domains = {
        domain: data["score"]
        for domain, data in domains.items()
        if data["score"] is not None
    }

    if not available_domains:

        st.info(
            "Record some preparation activity first."
        )

    else:

        weakest_domain = min(
            available_domains,
            key=available_domains.get
        )

        weakest_score = available_domains[weakest_domain]

        st.warning(
            f"Your current lowest-scoring area is "
            f"**{weakest_domain}** "
            f"with a score of {weakest_score}/100."
        )

        st.caption(
            "This identifies the lowest recorded score, "
            "not necessarily the most important area "
            "for every internship."
        )

    st.divider()

    # ------------------------------------------------
    # 7. DETAILED DOMAIN STATISTICS
    # ------------------------------------------------

    st.subheader("Preparation Statistics")

    with st.expander("DSA Details"):

        details = domains["DSA"]["details"]

        st.write(
            f"Total attempts: {details['total_attempts']}"
        )

        st.write(
            f"Independent solving rate: "
            f"{details['independent_rate']}%"
        )

        st.write(
            f"Attempts with known outcomes: "
            f"{details['known_outcomes']}"
        )

        if details["success_rate"] is not None:

            st.write(
                f"Success rate: {details['success_rate']}%"
            )

        else:

            st.info(
                "No known solve outcomes are available yet."
            )

    with st.expander("Core CS Details"):

        details = domains["Core CS"]["details"]

        st.write(
            f"Total topics: {details['total_topics']}"
        )

        st.write(
            f"Completed topics: {details['completed']}"
        )

        st.write(
            f"Completion rate: {details['completion_rate']}%"
        )

        st.write(
            f"Average confidence: "
            f"{details['average_confidence']}/5"
        )

    with st.expander("Aptitude Details"):

        details = domains["Aptitude"]["details"]

        st.write(
            f"Total practice sessions: "
            f"{details['total_sessions']}"
        )

        st.write(
            f"Total questions: {details['total_questions']}"
        )

        st.write(
            f"Correct answers: {details['correct_answers']}"
        )

        st.write(
            f"Accuracy: {details['accuracy']}%"
        )

    with st.expander("Mock Interview Details"):

        details = domains["Mock Interviews"]["details"]

        st.write(
            f"Total recorded answers: "
            f"{details['total_answers']}"
        )

        st.write(
            f"Average answer rating: "
            f"{details['average_rating']}/5"
        )

        st.write(
            f"Strong answer rate: {details['strong_rate']}%"
        )

    st.divider()

    # ------------------------------------------------
    # 8. RECOMMENDATIONS
    # ------------------------------------------------

    st.subheader("Recommended Next Steps")

    recommendations = result["recommendations"]

    for recommendation in recommendations:

        priority = recommendation["priority"]

        if priority == "High":

            st.error(
                f"**{recommendation['area']} — "
                f"{priority} Priority**\n\n"
                f"{recommendation['message']}"
            )

        elif priority == "Start":

            st.info(
                f"**{recommendation['area']} — "
                f"Get Started**\n\n"
                f"{recommendation['message']}"
            )

        elif priority == "Medium":

            st.warning(
                f"**{recommendation['area']} — "
                f"{priority} Priority**\n\n"
                f"{recommendation['message']}"
            )

        else:

            st.success(
                f"**{recommendation['area']} — "
                f"Maintain**\n\n"
                f"{recommendation['message']}"
            )

    st.divider()

    # ------------------------------------------------
    # 9. SCORE INTERPRETATION
    # ------------------------------------------------

    with st.expander("How is this score calculated?"):

        st.write(
            "The readiness score combines four preparation areas."
        )

        st.write("- DSA: 35%")
        st.write("- Core CS: 25%")
        st.write("- Aptitude: 20%")
        st.write("- Mock Interviews: 20%")

        st.write(
            "If an area has no recorded data, its weight is "
            "excluded and the remaining weights are normalized."
        )

        st.caption(
            "This is an internal preparation indicator. "
            "It does not predict internship selection."
        )


elif page == "Learning Insights":

    st.title("Intelligent Learning Insights")

    st.caption(
        "Understand your consistency, performance trends, "
        "topic mastery and recommended practice."
    )

    # ----------------------------------------------
    # FETCH DATA
    # ----------------------------------------------

    attempts = get_all_attempts()

    consistency = get_learning_consistency(attempts)

    trends = get_progress_trends(attempts)

    mastery = get_topic_mastery_summary(attempts)

    insights = get_learning_insights(attempts)

    summary = consistency["summary"]

    st.divider()

    # ----------------------------------------------
    # 1. CONSISTENCY OVERVIEW
    # ----------------------------------------------

    st.subheader("Learning Consistency")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Attempts",
        summary["total_attempts"]
    )

    c2.metric(
        "Active Days",
        summary["active_days"]
    )

    c3.metric(
        "Longest Streak",
        f"{summary['longest_streak']} days"
    )

    c4.metric(
        "Latest Recorded Streak",
        f"{summary['latest_recorded_streak']} days"
    )

    st.write(
        "Average attempts per active day:",
        summary["average_attempts_per_active_day"]
    )

    st.write(
        "Most active day:",
        summary["most_active_day"] or "No activity recorded"
    )

    daily = consistency["daily_activity"]

    if not daily.empty:

        st.write("### Daily Practice Activity")

        daily_chart = daily.copy()

        daily_chart["activity_date"] = (
            pd.to_datetime(daily_chart["activity_date"])
        )

        daily_chart = daily_chart.set_index(
            "activity_date"
        )

        st.bar_chart(
            daily_chart,
            y="attempts",
            y_label="Attempts"
        )

    else:

        st.info(
            "Record some DSA attempts to see your daily activity."
        )

    weekly = consistency["weekly_activity"]

    if not weekly.empty:

        st.write("### Weekly Practice Activity")

        weekly_chart = weekly.set_index("week")

        st.bar_chart(
            weekly_chart,
            y="attempts",
            y_label="Attempts"
        )

    st.divider()

    # ----------------------------------------------
    # 2. PERFORMANCE TRENDS
    # ----------------------------------------------

    st.subheader("Performance Trends")

    weekly_trends = trends["weekly"]

    if weekly_trends.empty:

        st.info(
            "Not enough valid attempt history to show trends."
        )

    else:

        trend_chart = weekly_trends.set_index("week")

        st.write("### Independent Solving Rate")

        st.line_chart(
            trend_chart,
            y="independent_rate",
            y_label="Independent rate (%)"
        )

        st.write("### Average Solving Time")

        st.line_chart(
            trend_chart,
            y="average_time",
            y_label="Average time"
        )

        st.write("### Mistake Rate")

        st.line_chart(
            trend_chart,
            y="mistake_rate",
            y_label="Mistake rate (%)"
        )

        if weekly_trends["success_rate"].notna().any():

            st.write("### Success Rate")

            st.line_chart(
                trend_chart,
                y="success_rate",
                y_label="Success rate (%)"
            )

    # ----------------------------------------------
    # PERIOD COMPARISON
    # ----------------------------------------------

    st.write("### Recent Period Comparison")

    comparison = trends["comparison"]

    if not comparison["available"]:

        st.info("No recorded attempts available.")

    elif comparison["previous"]["attempts"] == 0:

        st.info(
            "There are no attempts in the previous 14-day "
            "period, so a reliable period comparison is "
            "not available."
        )

    else:

        st.caption(
            f"Current: {comparison['current_period_start']} "
            f"to {comparison['current_period_end']} | "
            f"Previous: {comparison['previous_period_start']} "
            f"to {comparison['previous_period_end']}"
        )

        metrics = [
            ("Independent Rate", "independent_rate", "%"),
            ("Success Rate", "success_rate", "%"),
            ("Average Time", "average_time", " min"),
            ("Mistake Rate", "mistake_rate", "%")
        ]

        for label, key, suffix in metrics:

            change = comparison["changes"][key]

            if change is None:

                st.write(f"{label}: Not enough comparable data")

            else:

                st.write(
                    f"{label}: "
                    f"{change:+.2f}{suffix} "
                    "(current minus previous)"
                )

    st.divider()

    # ----------------------------------------------
    # 3. TOPIC MASTERY
    # ----------------------------------------------

    st.subheader("Topic Mastery")

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Topics Tracked",
        mastery["total_topics"]
    )

    m2.metric(
        "Mastered",
        mastery["mastered_topics"]
    )

    m3.metric(
        "Developing",
        mastery["developing_topics"]
    )

    m4.metric(
        "Needs Practice",
        mastery["needs_practice"]
    )

    st.write(
        "Average mastery:",
        (
            f"{mastery['average_mastery']}/100"
            if mastery["average_mastery"] is not None
            else "Not enough data"
        )
    )

    mastery_df = mastery["topics"]

    if mastery_df.empty:

        st.info(
            "Start recording attempts to build your topic mastery."
        )

    else:

        display_columns = [
            "topic",
            "total_attempts",
            "known_outcomes",
            "independent_rate",
            "success_rate",
            "mistake_free_rate",
            "mastery_score",
            "status"
        ]

        st.dataframe(
            mastery_df[display_columns],
            use_container_width=True,
            hide_index=True
        )

        scored_topics = mastery_df.dropna(
            subset=["mastery_score"]
        )

        if not scored_topics.empty:

            chart = scored_topics.set_index("topic")

            st.write("### Mastery Score by Topic")

            st.bar_chart(
                chart,
                y="mastery_score",
                y_label="Mastery score"
            )

    st.divider()

    # ----------------------------------------------
    # 4. STRONGEST AND WEAKEST TOPICS
    # ----------------------------------------------

    st.subheader("Topic Insights")

    weakest = insights["weakest_topic"]
    strongest = insights["strongest_topic"]

    left, right = st.columns(2)

    with left:

        st.write("**Lowest mastery**")

        if weakest is None:

            st.info("Not enough data yet.")

        else:

            st.warning(
                f"{weakest['topic']}: "
                f"{weakest['score']}/100"
            )

    with right:

        st.write("**Highest mastery**")

        if strongest is None:

            st.info("Not enough data yet.")

        else:

            st.success(
                f"{strongest['topic']}: "
                f"{strongest['score']}/100"
            )

    st.divider()

    # ----------------------------------------------
    # 5. PERSONALIZED RECOMMENDATIONS
    # ----------------------------------------------

    st.subheader("Recommended Next Steps")

    recommendations = insights["recommendations"]

    if not recommendations:

        st.info(
            "Add some attempts to receive personalized recommendations."
        )

    else:

        for item in recommendations:

            priority = item["priority"]

            message = (
                f"**{item['topic']} — {priority} Priority**\n\n"
                f"{item['reason']}\n\n"
                f"**Suggested action:** {item['action']}"
            )

            if priority == "High":

                st.error(message)

            elif priority == "Medium":

                st.warning(message)

            else:

                st.success(message)

    st.divider()

    # ----------------------------------------------
    # 6. METHODOLOGY
    # ----------------------------------------------

    with st.expander("How are these insights calculated?"):

        st.markdown(
            """
            **Learning consistency**
            - Based on recorded DSA attempt timestamps.
            - Active days contain at least one recorded attempt.
            - Streaks use consecutive calendar dates.

            **Progress trends**
            - Performance is grouped by calendar week.
            - Recent performance compares two consecutive
              14-day periods.
            - Unknown solve outcomes are excluded from
              success-rate calculations.

            **Topic mastery**
            - Independent solving: 40%.
            - Successful solving: 40%.
            - Mistake-free attempts: 20%.
            - At least three attempts are required.

            **Important limitation**

            These are indicators based on your recorded attempts.
            They do not prove long-term conceptual mastery.
            """
        )

elif page == "7-Day Practice Plan":

    st.title("7-Day Personalized Practice Plan")
    st.caption(
        "A short-term plan built from your pending revisions, "
        "topic mastery and recurring mistake patterns."
    )

    attempts = get_all_attempts()
    revision_tasks = get_revision_tasks()

    st.subheader("Plan Settings")
    settings_left, settings_right = st.columns(2)

    with settings_left:
        plan_days = st.slider(
            "Planning horizon (days)",
            min_value=1,
            max_value=14,
            value=7,
            key="practice_plan_days"
        )

    with settings_right:
        daily_capacity = st.slider(
            "Maximum tasks per day",
            min_value=1,
            max_value=5,
            value=3,
            key="practice_plan_capacity"
        )

    try:
        practice_plan = generate_practice_plan(
            attempts=attempts,
            revision_tasks=revision_tasks,
            start_date=date.today(),
            days=plan_days,
            tasks_per_day=daily_capacity
        )

        metric_left, metric_middle, metric_right = st.columns(3)
        metric_left.metric("Planned tasks", practice_plan["total_tasks"])
        metric_middle.metric("Days", practice_plan["days"])
        metric_right.metric(
            "Not scheduled",
            practice_plan["unscheduled_candidates"]
        )

        st.divider()

        if not practice_plan["scheduled_tasks"]:
            st.info(
                "There are no pending revisions or learning priorities "
                "to schedule yet. Record more attempts and add revisions "
                "to generate a personalized plan."
            )
        else:
            for day in practice_plan["daily_plan"]:
                with st.expander(
                    f"Day {day['day_number']} — {day['date']} "
                    f"({day['task_count']} tasks)",
                    expanded=(day["day_number"] == 1)
                ):
                    if not day["tasks"]:
                        st.caption("No tasks scheduled. Use this as a rest or catch-up day.")
                    for task_number, task in enumerate(day["tasks"], start=1):
                        st.markdown(
                            f"**{task_number}. {task['title']}**  "
                            f"`{task['kind']}` · {task['priority']} priority"
                        )
                        st.write(f"Topic: {task['topic']}")
                        st.write(task["reason"])
                        st.info(f"Suggested action: {task['action']}")
                        if task["kind"] == "Revision":
                            st.caption(
                                "This is an existing revision task. "
                                "Complete it in the Revision Scheduler."
                            )

        with st.expander("How this plan is generated"):
            st.markdown(
                """
                - Pending revisions are scheduled first.
                - Overdue revisions move to the first day of this plan.
                - Topics marked **Needs Practice** or **Developing**
                  are added using existing topic-mastery analytics.
                - Recurring mistake patterns become review tasks.
                - The daily task limit is respected.
                - This is a suggested plan, not an automatic change to "
                "your revision database.
                """
            )

    except Exception as error:
        st.error(f"Could not generate the practice plan: {error}")

elif page == "Mistake Intelligence":

    st.title("Mistake-to-Pattern Learning")

    st.caption(
        "Discover recurring problem-solving difficulties "
        "and identify what to improve."
    )

    # ------------------------------------------
    # FETCH DATA
    # ------------------------------------------

    attempts = get_all_attempts()

    pattern_summary = get_mistake_pattern_summary(
        attempts
    )

    weakness_summary = get_recurring_weakness_summary(
        attempts
    )

    trend_insights = get_pattern_trend_insights(
        attempts
    )

    learning_insights = get_mistake_learning_insights(
        attempts
    )

    st.divider()

    # ------------------------------------------
    # 1. OVERVIEW
    # ------------------------------------------

    st.subheader("Mistake Analysis Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Recorded Attempts",
        pattern_summary["total_attempts"]
    )

    col2.metric(
        "Mistake Attempts",
        pattern_summary["mistake_attempts"]
    )

    col3.metric(
        "Patterns Identified",
        pattern_summary["classified_patterns"]
    )

    col4.metric(
        "Recurring Patterns",
        weakness_summary["recurring_patterns"]
    )

    st.divider()

    # ------------------------------------------
    # 2. MOST COMMON PATTERN
    # ------------------------------------------

    st.subheader("Most Common Learning Difficulty")

    most_common = pattern_summary["most_common_pattern"]

    if most_common is None:

        st.info(
            "No mistakes have been recorded yet."
        )

    else:

        st.warning(
            f"Most common pattern: **{most_common}**"
        )

    # ------------------------------------------
    # 3. PATTERN FREQUENCY
    # ------------------------------------------

    st.subheader("Mistake Pattern Frequency")

    pattern_df = pattern_summary["pattern_statistics"]

    if pattern_df.empty:

        st.info(
            "Pattern statistics will appear after you record "
            "mistakes in your attempts."
        )

    else:

        chart_df = pattern_df.set_index("pattern")

        st.bar_chart(
            chart_df,
            y="occurrences",
            y_label="Number of occurrences"
        )

        st.dataframe(
            pattern_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ------------------------------------------
    # 4. RECURRING WEAKNESSES
    # ------------------------------------------

    st.subheader("Recurring Learning Difficulties")

    recurring_df = weakness_summary["patterns"]

    if recurring_df.empty:

        st.info(
            "No recurring patterns have been identified yet."
        )

    else:

        st.dataframe(
            recurring_df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Two or more occurrences are classified as recurring. "
            "Three or more receive high priority."
        )

    # ------------------------------------------
    # 5. TOPIC-PATTERN RELATIONSHIP
    # ------------------------------------------

    st.divider()

    st.subheader("Which Topics Are Affected?")

    topic_details = weakness_summary["topic_details"]

    if topic_details.empty:

        st.info(
            "No topic-level mistake information is available."
        )

    else:

        st.dataframe(
            topic_details,
            use_container_width=True,
            hide_index=True
        )

    # ------------------------------------------
    # 6. IMPROVEMENT TRENDS
    # ------------------------------------------

    st.divider()

    st.subheader("Pattern Improvement Trends")

    weekly = trend_insights["weekly"]

    if weekly.empty:

        st.info(
            "Record attempts with valid timestamps to see "
            "weekly mistake trends."
        )

    else:

        selected_patterns = st.multiselect(
            "Select learning patterns",
            options=sorted(weekly["pattern"].unique()),
            default=[
                "Logical Reasoning",
                "Edge Case Handling"
            ]
        )

        filtered = weekly[
            weekly["pattern"].isin(selected_patterns)
        ]

        if not filtered.empty:

            pivot = filtered.pivot(
                index="week",
                columns="pattern",
                values="error_rate"
            )

            st.line_chart(
                pivot,
                y_label="Mistake rate (%)"
            )

    # ------------------------------------------
    # 7. PERIOD COMPARISON
    # ------------------------------------------

    st.write("### Recent 14-Day Comparison")

    comparison = trend_insights["comparison"]

    if not comparison["available"]:

        st.info(
            "A comparison requires attempts in both the "
            "current and previous 14-day periods."
        )

    else:

        st.caption(
            f"Previous: {comparison['previous_period_start']} "
            f"to {comparison['previous_period_end']} | "
            f"Current: {comparison['current_period_start']} "
            f"to {comparison['current_period_end']}"
        )

        comparison_df = comparison["patterns"]

        comparison_df = comparison_df[
            (comparison_df["previous_occurrences"] > 0)
            | (comparison_df["current_occurrences"] > 0)
        ]

        if comparison_df.empty:

            st.info(
                "No classified mistake patterns were recorded "
                "in these periods."
            )

        else:

            st.dataframe(
                comparison_df[
                    [
                        "pattern",
                        "previous_occurrences",
                        "current_occurrences",
                        "previous_rate",
                        "current_rate",
                        "change",
                        "status"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "A negative change means the pattern occurred "
                "less frequently per attempt. This is not "
                "proof of conceptual improvement."
            )

    # ------------------------------------------
    # 8. PERSONALIZED RECOMMENDATIONS
    # ------------------------------------------

    st.divider()

    st.subheader("Your Recommended Actions")

    recommendations = (
        learning_insights["recommendations"]
    )

    if not recommendations:

        st.info(
            "No recurring mistakes to act on yet. "
            "Continue recording your attempts."
        )

    else:

        for item in recommendations:

            message = (
                f"**{item['pattern']}**\n\n"
                f"Priority: {item['priority']}\n\n"
                f"{item['reason']}\n\n"
                f"**Related topics:** "
                f"{', '.join(item['topics']) or 'Not available'}\n\n"
                f"**Recommended action:** {item['action']}"
            )

            if item["priority"] == "High":

                st.error(message)

            else:

                st.warning(message)

    # ------------------------------------------
    # 9. METHODOLOGY
    # ------------------------------------------

    st.divider()

    with st.expander("How does Mistake Intelligence work?"):

        st.markdown(
            """
            **Classification**

            Existing mistake categories are mapped to
            interpretable learning patterns using predefined
            rules.

            **Recurring weakness detection**

            - One occurrence: Isolated.
            - Two occurrences: Recurring.
            - Three or more occurrences: High priority.

            **Trend analysis**

            Pattern frequencies are compared relative to
            the total number of recorded attempts in each
            14-day period.

            **Limitations**

            This system uses manually recorded mistake labels.
            It does not inspect source code or independently
            diagnose conceptual weaknesses.

            Recommendations are suggestions, not guarantees
            of improved performance.
            """
        )

elif page == "Recommendation Evaluation":

    from datetime import date

    from services.mistake_recommendations import (
        get_mistake_recommendations
    )

    st.title("Recommendation Evaluation")

    st.caption(
        "Measure whether following personalized practice "
        "recommendations is associated with better performance."
    )

    attempts = get_all_attempts()

    experiments = get_recommendation_experiments()

    results = evaluate_all_experiments(
        experiments,
        attempts
    )

    summary = get_evaluation_summary(results)

    # ------------------------------------------
    # 1. OVERVIEW
    # ------------------------------------------

    st.subheader("Evaluation Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Experiments",
        summary["total_experiments"]
    )

    c2.metric(
        "Evaluated",
        summary["evaluated"]
    )

    c3.metric(
        "In Progress",
        summary["in_progress"]
    )

    c4.metric(
        "Insufficient Data",
        summary["insufficient_data"]
    )

    st.divider()

    # ------------------------------------------
    # 2. CREATE EXPERIMENT
    # ------------------------------------------

    st.subheader("Start a Recommendation Experiment")

    recommendations = get_mistake_recommendations(
        attempts
    )

    if not recommendations:

        st.info(
            "You need at least one recurring mistake pattern "
            "before starting an experiment. Record more "
            "problem attempts first."
        )

    else:

        with st.form("recommendation_experiment_form"):

            selected_index = st.selectbox(
                "Select a recommendation",
                options=list(range(len(recommendations))),
                format_func=lambda i: (
                    f"{recommendations[i]['pattern']} "
                    f"({recommendations[i]['priority']} priority)"
                )
            )

            selected = recommendations[selected_index]

            st.write("**Suggested action:**")
            st.write(selected["action"])

            topic_options = [
                "All Topics"
            ] + selected["topics"]

            selected_topic = st.selectbox(
                "Scope of experiment",
                options=topic_options
            )

            start_date = st.date_input(
                "Practice start date",
                value=date.today()
            )

            evaluation_days = st.selectbox(
                "Follow-up duration",
                options=[7, 14, 21, 28],
                index=1
            )

            notes = st.text_area(
                "What will you do to follow this recommendation?",
                placeholder=(
                    "Example: Solve five array problems, "
                    "paying special attention to boundaries."
                )
            )

            submitted = st.form_submit_button(
                "Start Experiment"
            )

            if submitted:

                try:

                    experiment_id = add_recommendation_experiment(
                        pattern=selected["pattern"],
                        topic=selected_topic,
                        recommendation=selected["action"],
                        start_date=start_date,
                        evaluation_days=evaluation_days,
                        notes=notes
                    )

                    st.success(
                        f"Experiment #{experiment_id} created."
                    )

                    st.rerun()

                except (ValueError, Exception) as error:

                    st.error(
                        f"Could not create experiment: {error}"
                    )

    st.divider()

    # ------------------------------------------
    # 3. EXPERIMENT HISTORY
    # ------------------------------------------

    st.subheader("Your Experiments")

    if not results:

        st.info(
            "You haven't started any recommendation experiments."
        )

    else:

        for result in results:

            with st.expander(
                f"#{result['experiment_id']} — "
                f"{result['pattern']} | {result['topic']}"
            ):

                st.write(
                    "**Recommendation:**",
                    result["recommendation"]
                )

                st.write(
                    "**Start date:**",
                    result["start_date"]
                )

                st.write(
                    "**Evaluation end:**",
                    result["evaluation_end"]
                )

                st.write(
                    "**Status:**",
                    result["status"]
                )

                baseline = result["baseline"]
                followup = result["followup"]

                c1, c2 = st.columns(2)

                with c1:

                    st.markdown("#### Baseline")

                    st.metric(
                        "Attempts",
                        baseline["total_attempts"]
                    )

                    st.metric(
                        "Pattern mistakes",
                        baseline["pattern_mistakes"]
                    )

                    st.metric(
                        "Mistake rate",
                        (
                            f"{baseline['mistake_rate']}%"
                            if baseline["mistake_rate"] is not None
                            else "Not available"
                        )
                    )

                    st.metric(
                        "Independent rate",
                        (
                            f"{baseline['independent_rate']}%"
                            if baseline["independent_rate"] is not None
                            else "Not available"
                        )
                    )

                with c2:

                    st.markdown("#### Follow-up")

                    st.metric(
                        "Attempts",
                        followup["total_attempts"]
                    )

                    st.metric(
                        "Pattern mistakes",
                        followup["pattern_mistakes"]
                    )

                    st.metric(
                        "Mistake rate",
                        (
                            f"{followup['mistake_rate']}%"
                            if followup["mistake_rate"] is not None
                            else "Not available"
                        )
                    )

                    st.metric(
                        "Independent rate",
                        (
                            f"{followup['independent_rate']}%"
                            if followup["independent_rate"] is not None
                            else "Not available"
                        )
                    )

                if result["status"] == "Evaluated":

                    st.markdown("#### Performance Changes")

                    m1, m2 = st.columns(2)

                    mistake_change = (
                        result["mistake_rate_change"]
                    )

                    independent_change = (
                        result["independent_rate_change"]
                    )

                    m1.metric(
                        "Mistake-rate change",
                        (
                            f"{mistake_change:+.2f} pp"
                            if mistake_change is not None
                            else "Not available"
                        ),
                        delta=(
                            f"{mistake_change:+.2f} pp"
                            if mistake_change is not None
                            else None
                        ),
                        delta_color="inverse"
                    )

                    m2.metric(
                        "Independent-rate change",
                        (
                            f"{independent_change:+.2f} pp"
                            if independent_change is not None
                            else "Not available"
                        ),
                        delta=(
                            f"{independent_change:+.2f} pp"
                            if independent_change is not None
                            else None
                        )
                    )

                elif result["status"] == "In Progress":

                    st.info(
                        "This experiment is still in progress. "
                        "Keep recording attempts in the selected "
                        "scope. Evaluation becomes available "
                        "after the follow-up period ends."
                    )

                else:

                    st.warning(
                        "The evaluation period has ended, but "
                        "one or both periods have fewer than "
                        "three attempts. More data is required."
                    )

                if st.button(
                    "Delete Experiment",
                    key=f"delete_experiment_{result['experiment_id']}"
                ):

                    delete_recommendation_experiment(
                        result["experiment_id"]
                    )

                    st.success("Experiment deleted.")

                    st.rerun()

    st.divider()

    # ------------------------------------------
    # 4. AGGREGATE RESULTS
    # ------------------------------------------

    st.subheader("Overall Evaluation Results")

    st.metric(
        "Experiments with lower mistake rates",
        summary["improved_mistake_rate"]
    )

    st.metric(
        "Experiments with higher independent-solving rates",
        summary["improved_independent_rate"]
    )

    st.caption(
        "These counts describe observed before-and-after "
        "changes. They do not establish that recommendations "
        "caused those changes."
    )

    # ------------------------------------------
    # 5. METHODOLOGY
    # ------------------------------------------

    with st.expander("Evaluation Methodology and Limitations"):

        st.markdown(
            """
            **Baseline:** The 14 calendar days before the
            experiment start date.

            **Follow-up:** The selected number of calendar
            days beginning on the start date.

            **Mistake rate:** Occurrences of the selected
            mistake pattern divided by all attempts in the
            selected topic scope.

            **Independent-solving rate:** Independently
            solved attempts divided by attempts with known
            solved outcomes.

            **Minimum data:** At least three attempts in
            each period are required for evaluation.

            **Important limitations:**

            - This is an observational before-and-after
              comparison.
            - Problem difficulty may differ between periods.
            - Practice frequency may change.
            - Other study activities may affect performance.
            - The system does not prove causation.
            """
        )



# --------------------------------------------------
# ADD PROBLEM
# --------------------------------------------------

elif page == "Add Problem":

    st.header("Add a Coding Problem")

    with st.form("problem_form"):

        title = st.text_input("Problem Title")

        platform = st.selectbox(
            "Platform",
            [
                "LeetCode", "Codeforces", "CodeChef",
                "AtCoder", "GeeksforGeeks", "Other"
            ]
        )

        topic = st.selectbox(
            "Topic",
            [
                "Arrays", "Strings", "Binary Search",
                "Two Pointers", "Sliding Window", "Sorting",
                "Hashing", "Linked Lists", "Stacks", "Queues",
                "Trees", "Graphs", "DP", "Greedy",
                "Backtracking", "Heaps", "Math",
                "Number Theory", "Other"
            ]
        )

        difficulty = st.selectbox(
            "Difficulty", ["Easy", "Medium", "Hard"]
        )

        url = st.text_input("Problem URL (optional)")

        submitted = st.form_submit_button("Add Problem")

        if submitted:
            if not title.strip():
                st.error("Please enter a problem title.")
            else:
                duplicate = any(
                    p["title"].strip().lower() == title.strip().lower()
                    and p["platform"] == platform
                    for p in problems
                )

                if duplicate:
                    st.error(
                        "This problem already exists "
                        "for the selected platform."
                    )
                else:
                    add_problem(
                        title.strip(),
                        platform,
                        topic,
                        difficulty,
                        url.strip()
                    )
                    st.success(f"Successfully added: {title}")
                    st.rerun()


# --------------------------------------------------
# RECORD ATTEMPT
# --------------------------------------------------

elif page == "Record Attempt":

    st.header("Record a Problem Attempt")

    if not problems:
        st.warning(
            "You haven't added any problems yet. "
            "Go to Add Problem first."
        )
    else:
        with st.form("attempt_form"):

            selected_problem = st.selectbox(
                "Select Problem",
                options=problems,
                format_func=lambda p: (
                    f"{p['title']} "
                    f"({p['platform']} - {p['difficulty']})"
                )
            )

            time_taken = st.number_input(
                "Time Taken (minutes)",
                min_value=1,
                max_value=1000,
                value=30,
                step=1
            )

            solved = st.checkbox("Did you solve this problem?")

            independent = st.checkbox(
                "Did you solve it independently?",
                disabled=not solved
            )

            approach = st.text_area("Approach Used")

            mistake = st.selectbox(
                "Mistake Type",
                [
                    "None",
                    "Couldn't identify approach",
                    "Incorrect logic",
                    "Missed edge case",
                    "Time complexity too high",
                    "Implementation error",
                    "Needed hints/editorial",
                    "Other"
                ]
            )

            notes = st.text_area("Additional Notes")

            submitted = st.form_submit_button("Save Attempt")

            if submitted:
                if not approach.strip():
                    st.error("Please describe the approach you used.")
                else:
                    add_attempt(
                        problem_id=selected_problem["id"],
                        time_taken=int(time_taken),
                        independent=independent,
                        approach=approach.strip(),
                        mistake=mistake,
                        notes=notes.strip(),
                        solved=solved
                    )

                    st.success("Attempt recorded successfully!")
                    st.rerun()


# --------------------------------------------------
# PROBLEM HISTORY
# --------------------------------------------------

elif page == "Problem History":

    st.header("Problem and Attempt History")

    if not problems:
        st.info("No problems have been added yet.")
    else:
        st.subheader("Registered Problems")

        problems_df = pd.DataFrame(problems)

        st.dataframe(
            problems_df,
            use_container_width=True,
            hide_index=True
        )

    st.divider()
    st.subheader("Recorded Attempts")

    if not attempts:
        st.info("No attempts have been recorded yet.")
    else:
        history_df = pd.DataFrame(attempts)

        display_columns = [
            "title", "platform", "topic", "difficulty",
            "time_taken", "solved", "independent",
            "mistake", "approach", "notes", "attempted_at"
        ]

        history_df = history_df[display_columns].copy()

        history_df["solved"] = history_df["solved"].map({
            1: "Yes",
            0: "No"
        }).fillna("Unknown")

        history_df["independent"] = history_df["independent"].map({
            1: "Yes",
            0: "No"
        })

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# DATA MANAGEMENT
# --------------------------------------------------

elif page == "Data Management":

    show_data_management_page()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AlgoMentor | Built to improve problem-solving "
    "through consistent practice and reflection."
)
