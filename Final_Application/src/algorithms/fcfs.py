"""First-Come, First-Served (FCFS) Scheduling Algorithm.

Schedules incoming tasks sequentially in arrival order.
Assigns each task to the Virtual Machine with the earliest available time.
"""

from typing import List
from src.algorithms.base import BaseScheduler
from src.models.task import Task
from src.models.datacenter import Datacenter


class FCFSScheduler(BaseScheduler):
    """FCFS Cloud Task Scheduler.

    Policy:
        - Tasks are evaluated strictly in their order of arrival.
        - For each task, the VM that becomes idle earliest (minimum available_time) is selected.
        - Ties are broken deterministically by VM identifier order.
        - Non-preemptive execution.
    """

    def __init__(self):
        super().__init__(name="FCFS")

    def _schedule_implementation(self, tasks: List[Task], datacenter: Datacenter) -> None:
        # Sort by arrival time to guarantee arrival order (preserves input order for batch arrival)
        tasks_in_arrival_order = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))

        for task in tasks_in_arrival_order:
            best_vm = datacenter.get_earliest_available_vm()
            best_vm.assign_task(task)
