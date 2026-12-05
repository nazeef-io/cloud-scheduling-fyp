"""Task Model.

Represents an independent compute task in the cloud scheduling environment.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class Task:
    """Represents a discrete computational task.

    Attributes:
        task_id: Unique task identifier (e.g., 'task_0').
        task_length: Computational workload in Million Instructions (MI).
        arrival_time: Submission timestamp in seconds (default 0.0).
        start_time: Scheduled start timestamp in seconds.
        finish_time: Scheduled completion timestamp in seconds.
        execution_time: Computed duration on the assigned VM in seconds.
        assigned_vm: Identifier of the assigned Virtual Machine (e.g., 'VM1').
    """
    task_id: str
    task_length: float
    arrival_time: float = 0.0
    start_time: Optional[float] = None
    finish_time: Optional[float] = None
    execution_time: Optional[float] = None
    assigned_vm: Optional[str] = None

    def __post_init__(self):
        if self.task_length <= 0:
            raise ValueError(f"Task length must be strictly positive, got {self.task_length} for {self.task_id}")
        if self.arrival_time < 0:
            raise ValueError(f"Arrival time cannot be negative, got {self.arrival_time} for {self.task_id}")

    def reset(self) -> None:
        """Reset scheduling state to allow running another scheduling algorithm."""
        self.start_time = None
        self.finish_time = None
        self.execution_time = None
        self.assigned_vm = None

    @property
    def is_scheduled(self) -> bool:
        """Return True if task has been scheduled and assigned to a VM."""
        return self.assigned_vm is not None and self.finish_time is not None

    def to_dict(self) -> Dict[str, Any]:
        """Convert task scheduling record to a dictionary for CSV/DataFrame export."""
        return {
            "task_id": self.task_id,
            "task_length_mi": self.task_length,
            "arrival_time": self.arrival_time,
            "assigned_vm": self.assigned_vm,
            "start_time": self.start_time,
            "finish_time": self.finish_time,
            "execution_time": self.execution_time,
        }
