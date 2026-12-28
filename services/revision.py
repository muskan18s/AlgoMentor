
from datetime import date, timedelta

import pandas as pd

from database.db import (
    add_revision_task,
    get_revision_tasks,
    complete_revision_task,
    get_latest_completed_revision
)


# Maximum interval sequence for independent revisions.
INTERVALS = [1, 3, 7, 14, 30]


def get_next_interval(previous_interval, result):
    """
    Determine the next revision interval.

    independent:
        Move to the next interval in the sequence.

    assisted:
        Reduce the previous interval.

    not_solved:
        Schedule again after one day.
    """

    if result == "not_solved":
        return 1

    if result == "assisted":
        return max(1, previous_interval // 2)

    if result == "independent":

        if previous_interval not in INTERVALS:
            return 3

        current_index = INTERVALS.index(previous_interval)

        next_index = min(
            current_index + 1,
            len(INTERVALS) - 1
        )

        return INTERVALS[next_index]

    raise ValueError("Invalid revision result.")


def schedule_first_revision(problem_id):
    """
    Create the first revision task for a problem.
    The first revision is scheduled one day later.
    """

    tasks = get_revision_tasks()

    # Prevent duplicate pending revision tasks.
    for task in tasks:
        if (
            task["problem_id"] == problem_id
            and task["status"] == "pending"
        ):
            return None

    scheduled_date = date.today() + timedelta(days=1)

    return add_revision_task(
        problem_id=problem_id,
        scheduled_date=scheduled_date.isoformat(),
        interval_days=1
    )


def finish_revision(task_id, result):
    """
    Complete a revision and automatically schedule
    the next revision using the adaptive interval.
    """

    tasks = get_revision_tasks()

    current_task = next(
        (
            task for task in tasks
            if task["id"] == task_id
        ),
        None
    )

    if current_task is None:
        raise ValueError("Revision task not found.")

    if current_task["status"] != "pending":
        raise ValueError("This revision is already completed.")

    problem_id = current_task["problem_id"]

    # Mark the current revision as completed.
    updated = complete_revision_task(
        task_id=task_id,
        result=result
    )

    if not updated:
        raise ValueError("Could not complete this revision.")

    # Calculate the next interval.
    next_interval = get_next_interval(
        current_task["interval_days"],
        result
    )

    next_date = date.today() + timedelta(days=next_interval)

    # Schedule the next revision.
    next_task_id = add_revision_task(
        problem_id=problem_id,
        scheduled_date=next_date.isoformat(),
        interval_days=next_interval
    )

    return {
        "problem_id": problem_id,
        "next_task_id": next_task_id,
        "next_interval": next_interval,
        "next_date": next_date
    }


def get_revision_summary():
    """
    Separate pending revisions into overdue,
    due today, and upcoming categories.
    """

    tasks = get_revision_tasks()

    if not tasks:
        return {
            "overdue": [],
            "today": [],
            "upcoming": [],
            "completed": []
        }

    today = date.today()

    overdue = []
    due_today = []
    upcoming = []
    completed = []

    for task in tasks:

        if task["status"] == "completed":
            completed.append(task)
            continue

        scheduled = date.fromisoformat(
            str(task["scheduled_date"])
        )

        if scheduled < today:
            overdue.append(task)

        elif scheduled == today:
            due_today.append(task)

        else:
            upcoming.append(task)

    return {
        "overdue": overdue,
        "today": due_today,
        "upcoming": upcoming,
        "completed": completed
    }


def get_revision_dataframe():
    """
    Return revision history as a pandas DataFrame.
    """

    tasks = get_revision_tasks()

    if not tasks:
        return pd.DataFrame()

    return pd.DataFrame(tasks)
