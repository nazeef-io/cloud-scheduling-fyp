"""Shortest Job First (SJF) Scheduling Algorithm.

Prioritizes tasks with the smallest workload lengths (MI).
Assigns each sorted task to the Virtual Machine with the earliest available time.
"""

from typing import List
from src.algorithms.base import BaseScheduler
from src.models.task import Task
from src.models.datacenter import Datacenter


class SJFScheduler(BaseScheduler):
    """SJF Cloud Task Scheduler (Non-Preemptive).

    Policy:
        - Tasks are prioritized in ascending order of task length (workload in MI).
        - Ties in task length are broken deterministically by task identifier.
        - Each prioritized task is dispatched to the VM that becomes idle earliest.
        - Non-preemptive execution.
    """

    def __init__(self):
        super().__init__(name="SJF")

    def _schedule_implementation(self, tasks: List[Task], datacenter: Datacenter) -> None:
        # Sort tasks ascending by task length (shortest jobs first)
        sorted_tasks = sorted(tasks, key=lambda t: (t.task_length, t.task_id))

        for task in sorted_tasks:
            best_vm = datacenter.get_earliest_available_vm()
            best_vm.assign_task(task)
