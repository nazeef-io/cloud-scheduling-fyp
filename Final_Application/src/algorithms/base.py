"""Base Scheduler Interface.

Provides the common scheduling interface, state isolation, and validation logic.
"""

from abc import ABC, abstractmethod
import time
import copy
from typing import List, Tuple
from src.models.task import Task
from src.models.datacenter import Datacenter


class BaseScheduler(ABC):
    """Abstract base class for all task scheduling algorithms."""

    def __init__(self, name: str):
        self.name: str = name
        self.algorithm_execution_time_seconds: float = 0.0

    @abstractmethod
    def _schedule_implementation(self, tasks: List[Task], datacenter: Datacenter) -> None:
        """Core scheduling logic to be implemented by concrete subclasses."""
        pass

    def schedule(self, tasks: List[Task], datacenter: Datacenter) -> Tuple[List[Task], Datacenter]:
        """Execute the scheduling policy on a clone of tasks and datacenter.

        Returns:
            Tuple of (scheduled_tasks, populated_datacenter).
        """
        if not tasks:
            raise ValueError(f"{self.name} cannot schedule an empty task list.")
        if datacenter.vm_count == 0:
            raise ValueError(f"{self.name} cannot schedule on a datacenter with zero VMs.")

        # Create defensive copies to ensure pristine state
        tasks_copy = [copy.deepcopy(t) for t in tasks]
        for t in tasks_copy:
            t.reset()

        datacenter_copy = copy.deepcopy(datacenter)
        datacenter_copy.reset()

        start_time = time.perf_counter()
        self._schedule_implementation(tasks_copy, datacenter_copy)
        self.algorithm_execution_time_seconds = time.perf_counter() - start_time

        self._validate_schedule(tasks_copy, datacenter_copy)
        return tasks_copy, datacenter_copy

    def _validate_schedule(self, tasks: List[Task], datacenter: Datacenter) -> None:
        """Sanity check to guarantee every task has been scheduled properly."""
        valid_vm_ids = set(datacenter.vms.keys())
        for task in tasks:
            if not task.is_scheduled:
                raise RuntimeError(f"Task {task.task_id} was left unscheduled by {self.name}.")
            if task.assigned_vm not in valid_vm_ids:
                raise RuntimeError(
                    f"Task {task.task_id} assigned to non-existent VM {task.assigned_vm} by {self.name}."
                )
            if task.start_time is None or task.finish_time is None or task.execution_time is None:
                raise RuntimeError(f"Task {task.task_id} missing timing metrics after scheduling.")
            if task.start_time < task.arrival_time:
                raise RuntimeError(f"Task {task.task_id} started before arrival time.")
            if task.finish_time < task.start_time:
                raise RuntimeError(f"Task {task.task_id} has finish_time < start_time.")
            if task.execution_time <= 0:
                raise RuntimeError(f"Task {task.task_id} has non-positive execution_time.")
