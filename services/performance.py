
import statistics
import time


def benchmark_query(
    connection,
    query,
    params=(),
    iterations=10
):
    """
    Measure database query execution time.

    Returns average, minimum, maximum, and median execution time
    in milliseconds.
    """

    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise ValueError("Iterations must be an integer.")

    if iterations <= 0:
        raise ValueError("Iterations must be greater than zero.")

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    execution_times = []

    for _ in range(iterations):
        start_time = time.perf_counter()

        cursor = connection.execute(query, params)
        cursor.fetchall()

        end_time = time.perf_counter()

        execution_times.append(
            (end_time - start_time) * 1000
        )

    return {
        "iterations": iterations,
        "average_ms": statistics.mean(execution_times),
        "minimum_ms": min(execution_times),
        "maximum_ms": max(execution_times),
        "median_ms": statistics.median(execution_times),
    }
