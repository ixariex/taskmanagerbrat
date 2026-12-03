


from typing import Sequence

import task_optimizer


ACTIVE_STATUSES = {"new", "in_progress"}


def _convert_to_cpp_task(task_row: tuple):


    if len(task_row) < 8:
        raise ValueError(
            "Invalid task row: expected at least 8 fields."
        )

    status = task_row[7]

    if status not in ACTIVE_STATUSES:
        return None

    cpp_task = task_optimizer.Task()

    cpp_task.id = int(task_row[0])
    cpp_task.title = str(task_row[1])
    cpp_task.importance = int(task_row[3])
    cpp_task.urgency = int(task_row[4])
    cpp_task.difficulty = int(task_row[5])


    cpp_task.estimated_time = 0

    return cpp_task


def optimize_tasks(task_rows: Sequence[tuple]) -> list[tuple]:


    cpp_tasks = []
    original_tasks = {}

    for task_row in task_rows:
        cpp_task = _convert_to_cpp_task(task_row)

        if cpp_task is None:
            continue

        task_id = int(task_row[0])

        cpp_tasks.append(cpp_task)
        original_tasks[task_id] = task_row

    if not cpp_tasks:
        return []

    sorted_cpp_tasks = task_optimizer.sort_tasks(cpp_tasks)

    optimized_rows = [
        original_tasks[int(cpp_task.id)]
        for cpp_task in sorted_cpp_tasks
    ]

    return optimized_rows


def calculate_task_priority(task_row: tuple) -> float:

    cpp_task = _convert_to_cpp_task(task_row)

    if cpp_task is None:
        raise ValueError(
            "Cannot calculate priority for a completed task."
        )

    return float(
        task_optimizer.calculate_priority(cpp_task)
    )
