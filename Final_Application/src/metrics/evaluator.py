"""Metrics Evaluation Engine.

Computes scheduling performance metrics:
    - Makespan (Equation 7)
    - Resource Utilization (Equation 8)
    - Throughput (Equation 9)
    - Average Turnaround Time & Average Waiting Time
    - Per-VM Resource Utilization
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from src.models.task import Task
from src.models.datacenter import Datacenter


@dataclass
class SimulationMetrics:
    """Encapsulates the evaluated performance metrics of a simulation run."""
    algorithm: str
    task_count: int
    makespan_seconds: float
    resource_utilization_percent: float
    throughput_tasks_per_sec: float
    avg_turnaround_time_seconds: float
    avg_waiting_time_seconds: float
    vm_utilization_breakdown: Dict[str, float]
    algorithm_execution_time_seconds: float

    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to a flattened dictionary suitable for CSV storage."""
        return {
            "algorithm": self.algorithm,
            "task_count": self.task_count,
            "makespan": round(self.makespan_seconds, 4),
            "resource_utilization": round(self.resource_utilization_percent, 2),
            "throughput": round(self.throughput_tasks_per_sec, 4),
            "avg_turnaround_time": round(self.avg_turnaround_time_seconds, 4),
            "avg_waiting_time": round(self.avg_waiting_time_seconds, 4),
            "algorithm_overhead_sec": round(self.algorithm_execution_time_seconds, 6),
        }


class MetricsEvaluator:
    """Evaluates scheduling execution metrics on scheduled tasks and datacenter."""

    @staticmethod
    def evaluate(
        algorithm_name: str,
        tasks: List[Task],
        datacenter: Datacenter,
        algorithm_execution_time: float = 0.0,
    ) -> SimulationMetrics:
        """Compute all metrics for a scheduled batch of tasks on a datacenter."""
        if not tasks:
            raise ValueError("Cannot evaluate metrics for an empty task list.")
        if datacenter.vm_count == 0:
            raise ValueError("Datacenter contains zero VMs.")

        num_tasks = len(tasks)
        num_vms = datacenter.vm_count

        # 1. Makespan = max(finish_time of all tasks) = max(available_time of all VMs)
        makespan = max(vm.available_time for vm in datacenter.vm_list)
        if makespan <= 0:
            raise ValueError(f"Calculated makespan must be positive, got {makespan}")

        # 2. Total busy time across all VMs
        total_busy_time = sum(vm.busy_time for vm in datacenter.vm_list)

        # 3. Overall Average Resource Utilization (ARU)
        # Utilization = (total_busy_time / (num_vms * makespan)) * 100
        resource_utilization = (total_busy_time / (num_vms * makespan)) * 100.0

        # Bound utilization mathematically between [0, 100]%
        resource_utilization = max(0.0, min(100.0, resource_utilization))

        # 4. Throughput = completed_tasks / makespan (tasks/second)
        throughput = num_tasks / makespan

        # 5. Average Turnaround Time (Finish - Arrival)
        turnaround_times = [
            (t.finish_time - t.arrival_time)
            for t in tasks
            if t.finish_time is not None
        ]
        avg_turnaround_time = sum(turnaround_times) / num_tasks

        # 6. Average Waiting Time (Start - Arrival)
        waiting_times = [
            (t.start_time - t.arrival_time)
            for t in tasks
            if t.start_time is not None
        ]
        avg_waiting_time = sum(waiting_times) / num_tasks

        # 7. Per-VM Utilization breakdown
        vm_utilization_breakdown = {
            vm.vm_id: round((vm.busy_time / makespan) * 100.0, 2)
            for vm in datacenter.vm_list
        }

        return SimulationMetrics(
            algorithm=algorithm_name,
            task_count=num_tasks,
            makespan_seconds=makespan,
            resource_utilization_percent=resource_utilization,
            throughput_tasks_per_sec=throughput,
            avg_turnaround_time_seconds=avg_turnaround_time,
            avg_waiting_time_seconds=avg_waiting_time,
            vm_utilization_breakdown=vm_utilization_breakdown,
            algorithm_execution_time_seconds=algorithm_execution_time,
        )
