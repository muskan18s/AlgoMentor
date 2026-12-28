"""Build a practical short-term DSA plan from existing AlgoMentor analytics.

The plan is generated in memory. It does not create or modify database records.
"""

from datetime import date, datetime, timedelta

from services.topic_mastery import calculate_topic_mastery
from services.weakness_patterns import get_recurring_patterns


DEFAULT_DAYS = 7
DEFAULT_TASKS_PER_DAY = 3
MAX_DAYS = 14
MAX_TASKS_PER_DAY = 5


def _parse_start_date(start_date):
    if start_date is None:
        return date.today()
    if isinstance(start_date, datetime):
        return start_date.date()
    if isinstance(start_date, date):
        return start_date
    if isinstance(start_date, str):
        try:
            return date.fromisoformat(start_date)
        except ValueError as error:
            raise ValueError("start_date must use YYYY-MM-DD format.") from error
    raise ValueError("start_date must be a date, datetime, or ISO date string.")


def _validate_plan_size(days, tasks_per_day):
    if isinstance(days, bool) or not isinstance(days, int):
        raise ValueError("days must be an integer.")
    if not 1 <= days <= MAX_DAYS:
        raise ValueError(f"days must be between 1 and {MAX_DAYS}.")

    if isinstance(tasks_per_day, bool) or not isinstance(tasks_per_day, int):
        raise ValueError("tasks_per_day must be an integer.")
    if not 1 <= tasks_per_day <= MAX_TASKS_PER_DAY:
        raise ValueError(
            f"tasks_per_day must be between 1 and {MAX_TASKS_PER_DAY}."
        )


def _build_candidates(attempts, revision_tasks):
    candidates = []

    # Pending revisions are the highest-priority work because they
    # already have a scheduled date in the user's revision system.
    for task in revision_tasks or []:
        if task.get("status") != "pending":
            continue

        scheduled = task.get("scheduled_date")
        if not scheduled:
            continue

        try:
            due_date = date.fromisoformat(str(scheduled)[:10])
        except ValueError:
            continue

        candidates.append({
            "kind": "Revision",
            "title": f"Revise: {task.get('title') or 'Untitled problem'}",
            "topic": task.get("topic") or "Unspecified",
            "priority": "High",
            "reason": "This problem already has a pending revision.",
            "action": "Attempt it again before opening the previous solution.",
            "due_date": due_date,
            "revision_id": task.get("id"),
            "_order": 0
        })

    mastery = calculate_topic_mastery(attempts or [])
    if not mastery.empty:
        weak_topics = mastery[
            mastery["status"].isin(["Needs Practice", "Developing"])
        ].sort_values(
            by=["mastery_score", "total_attempts"],
            ascending=[True, False],
            na_position="first"
        )

        for row in weak_topics.to_dict("records"):
            status = row["status"]
            candidates.append({
                "kind": "Topic Practice",
                "title": f"Focused practice: {row['topic']}",
                "topic": row["topic"],
                "priority": "High" if status == "Needs Practice" else "Medium",
                "reason": (
                    f"Topic mastery is {row['mastery_score']}/100."
                    if row.get("mastery_score") is not None
                    else "More attempts are needed to estimate topic mastery."
                ),
                "action": (
                    "Solve two problems independently, then review "
                    "the approach and edge cases."
                ),
                "due_date": None,
                "revision_id": None,
                "_order": 1
            })

    patterns = get_recurring_patterns(attempts or [])
    if not patterns.empty:
        for row in patterns.to_dict("records"):
            if row.get("status") != "Recurring":
                continue
            pattern = row["pattern"]
            candidates.append({
                "kind": "Mistake Review",
                "title": f"Review recurring pattern: {pattern}",
                "topic": "Cross-topic",
                "priority": row.get("priority", "Medium"),
                "reason": (
                    f"This mistake pattern has appeared "
                    f"{int(row['occurrences'])} times."
                ),
                "action": (
                    "Review two past examples, write the lesson learned, "
                    "and apply it to one fresh problem."
                ),
                "due_date": None,
                "revision_id": None,
                "_order": 2
            })

    # Stable sorting keeps due revisions first, then higher-priority
    # learning tasks, without relying on DataFrame row indexes.
    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    candidates.sort(
        key=lambda item: (
            item["_order"],
            item["due_date"] or date.max,
            priority_rank.get(item["priority"], 3),
            item["title"]
        )
    )
    return candidates


def generate_practice_plan(
    attempts,
    revision_tasks,
    start_date=None,
    days=DEFAULT_DAYS,
    tasks_per_day=DEFAULT_TASKS_PER_DAY
):
    """Return a bounded day-by-day practice plan without changing the DB."""
    _validate_plan_size(days, tasks_per_day)
    start = _parse_start_date(start_date)
    end = start + timedelta(days=days - 1)

    candidates = _build_candidates(attempts, revision_tasks)

    # Move overdue revisions to the first day of the plan. Future revisions
    # retain their due date, but dates beyond the plan window are excluded.
    eligible = []
    for item in candidates:
        due = item["due_date"]
        if item["kind"] == "Revision":
            if due > end:
                continue
            assigned = max(due, start)
        else:
            assigned = None
        item = {key: value for key, value in item.items() if not key.startswith("_")}
        item["scheduled_date"] = assigned
        eligible.append(item)

    plan = []
    remaining = []

    # Reserve revisions first, but never exceed the selected daily capacity.
    # If several revisions collide on one date, move overflow to the next
    # available day in the plan window.
    daily_counts = {}
    unplaced_revisions = 0

    for item in eligible:
        if item["kind"] != "Revision":
            remaining.append(item)
            continue

        assigned = None
        due_date = item["scheduled_date"]
        first_offset = (due_date - start).days

        for offset in range(max(0, first_offset), days):
            candidate_date = start + timedelta(days=offset)
            if daily_counts.get(candidate_date, 0) < tasks_per_day:
                assigned = candidate_date
                break

        if assigned is None:
            unplaced_revisions += 1
            continue

        item["scheduled_date"] = assigned
        plan.append(item)
        daily_counts[assigned] = daily_counts.get(assigned, 0) + 1

    # Fill available daily slots with topic practice and mistake reviews.
    for item in remaining:
        assigned = None
        for offset in range(days):
            candidate_date = start + timedelta(days=offset)
            if daily_counts.get(candidate_date, 0) < tasks_per_day:
                assigned = candidate_date
                break
        if assigned is None:
            continue
        item["scheduled_date"] = assigned
        plan.append(item)
        daily_counts[assigned] = daily_counts.get(assigned, 0) + 1

    plan.sort(
        key=lambda item: (
            item["scheduled_date"],
            0 if item["kind"] == "Revision" else 1,
            item["title"]
        )
    )

    daily_plan = []
    for offset in range(days):
        current_date = start + timedelta(days=offset)
        tasks = [
            item for item in plan
            if item["scheduled_date"] == current_date
        ]
        daily_plan.append({
            "date": current_date.isoformat(),
            "day_number": offset + 1,
            "tasks": tasks,
            "task_count": len(tasks)
        })

    return {
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days": days,
        "tasks_per_day": tasks_per_day,
        "total_tasks": len(plan),
        "scheduled_tasks": plan,
        "daily_plan": daily_plan,
        "unscheduled_candidates": max(0, len(eligible) - len(plan))
    }
