"""Earliest Finish Time (EFT) Scheduling Algorithm.

Calculates the projected completion time across all candidate VMs.
Assigns each task to the VM that will complete it at the earliest absolute time.
"""

from typing import List
from src.algorithms.base import BaseScheduler
from src.models.task import Task
from src.models.datacenter import Datacenter
from src.models.vm import VirtualMachine


class EFTScheduler(BaseScheduler):
    """EFT Cloud Task Scheduler.

    Policy:
        - For every incoming task, evaluates all VMs in the datacenter.
        - Calculates Projected Finish Time = max(VM.available_time, Task.arrival_time) + (Task_Length / VM_MIPS).
        - Selects the VM producing the absolute minimum projected finish time.
        - Ties are broken deterministically by VM identifier order.
        - Non-preemptive execution.
    """

    def __init__(self):
        super().__init__(name="EFT")

    def _schedule_implementation(self, tasks: List[Task], datacenter: Datacenter) -> None:
        # Evaluate tasks in arrival sequence
        tasks_in_arrival_order = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))

        for task in tasks_in_arrival_order:
            best_vm: VirtualMachine = min(
                datacenter.vm_list,
                key=lambda vm: (vm.calculate_estimated_finish_time(task), vm.vm_id),
            )
            best_vm.assign_task(task)
