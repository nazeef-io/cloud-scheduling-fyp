"""Virtual Machine Model.

Represents a heterogeneous virtual machine provisioned inside the datacenter.
"""

from typing import List, Dict, Any
from src.models.task import Task


class VirtualMachine:
    """Represents a Virtual Machine with specific MIPS processing capacity.

    Attributes:
        vm_id: Unique string identifier (e.g., 'VM1').
        mips: Processing capacity in Million Instructions Per Second (MIPS).
        available_time: The timestamp when this VM will finish currently assigned tasks.
        assigned_tasks: List of Task objects scheduled on this VM in sequential execution order.
    """

    def __init__(self, vm_id: str, mips: float):
        if mips <= 0:
            raise ValueError(f"VM processing capacity (MIPS) must be strictly positive, got {mips} for {vm_id}")
        self.vm_id: str = vm_id
        self.mips: float = float(mips)
        self.available_time: float = 0.0
        self.assigned_tasks: List[Task] = []

    @property
    def processing_capacity(self) -> float:
        """Alias for MIPS processing capacity."""
        return self.mips

    def calculate_execution_time(self, task: Task) -> float:
        """Compute execution duration in seconds: ET = Task_Length (MI) / VM_MIPS."""
        return task.task_length / self.mips

    def calculate_estimated_finish_time(self, task: Task) -> float:
        """Compute projected finish time: EFT = max(available_time, arrival_time) + ET."""
        start_time = max(self.available_time, task.arrival_time)
        return start_time + self.calculate_execution_time(task)

    def assign_task(self, task: Task) -> None:
        """Assign task to this VM and advance availability under non-preemptive execution."""
        start_time = max(self.available_time, task.arrival_time)
        exec_time = self.calculate_execution_time(task)
        finish_time = start_time + exec_time

        task.start_time = start_time
        task.execution_time = exec_time
        task.finish_time = finish_time
        task.assigned_vm = self.vm_id

        self.available_time = finish_time
        self.assigned_tasks.append(task)

    @property
    def busy_time(self) -> float:
        """Total computational active time in seconds."""
        return sum(t.execution_time for t in self.assigned_tasks if t.execution_time is not None)

    @property
    def task_count(self) -> int:
        """Number of tasks assigned to this VM."""
        return len(self.assigned_tasks)

    def reset(self) -> None:
        """Reset VM state to idle at timestamp 0.0."""
        self.available_time = 0.0
        self.assigned_tasks.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Summary representation of VM performance state."""
        return {
            "vm_id": self.vm_id,
            "mips": self.mips,
            "tasks_assigned": self.task_count,
            "busy_time_seconds": self.busy_time,
            "available_time": self.available_time,
        }

    def __repr__(self) -> str:
        return f"VirtualMachine({self.vm_id}, MIPS={self.mips}, tasks={self.task_count}, available={self.available_time:.2f}s)"
