"""Quick demonstration script for Cloud Task Scheduling Simulation.

Runs a quick comparison of FCFS, SJF, and EFT on 100 tasks using
the 10-VM datacenter specifications from IEEE Access Table 5.
"""

from src.models.datacenter import Datacenter
from src.dataset.loader import GoCJLoader
from src.algorithms.fcfs import FCFSScheduler
from src.algorithms.sjf import SJFScheduler
from src.algorithms.eft import EFTScheduler
from src.metrics.evaluator import MetricsEvaluator


def main():
    print("=" * 70)
    print("Cloud Task Scheduling Simulation - Quick Demo (100 Tasks)")
    print("=" * 70)

    # 1. Load 100 tasks from official GoCJ dataset
    tasks = GoCJLoader.load_tasks(task_count=100, mode="benchmark")
    stats = GoCJLoader.compute_statistics(tasks)
    print(f"Loaded {len(tasks)} tasks.")
    print(f"Task Workload: Min = {stats['min_mi']:,.0f} MI, Max = {stats['max_mi']:,.0f} MI, Avg = {stats['mean_mi']:,.0f} MI\n")

    # 2. Setup datacenter with 10 heterogeneous VMs (Table 5)
    datacenter = Datacenter()
    print("10-VM Datacenter Setup (Table 5):")
    for vm in datacenter.vm_list:
        print(f"  {vm.vm_id:<6}: {vm.mips:>6,.0f} MIPS")
    print(f"Total Processing Capacity: {datacenter.total_capacity_mips:,.0f} MIPS\n")

    # 3. Run each scheduler
    schedulers = [
        ("FCFS", FCFSScheduler()),
        ("SJF", SJFScheduler()),
        ("EFT", EFTScheduler()),
    ]

    print("-" * 70)
    print(f"{'Algorithm':<10} | {'Makespan (s)':<14} | {'Utilization':<14} | {'Throughput':<14}")
    print("-" * 70)

    for name, scheduler in schedulers:
        # Schedule tasks on fresh datacenter instance
        scheduled_tasks, scheduled_dc = scheduler.schedule(tasks, datacenter)

        # Evaluate performance metrics
        metrics = MetricsEvaluator.evaluate(
            algorithm_name=name,
            tasks=scheduled_tasks,
            datacenter=scheduled_dc,
            algorithm_execution_time=scheduler.algorithm_execution_time_seconds,
        )

        print(
            f"{name:<10} | "
            f"{metrics.makespan_seconds:>12.2f} s | "
            f"{metrics.resource_utilization_percent:>11.2f} % | "
            f"{metrics.throughput_tasks_per_sec:>10.4f} tasks/s"
        )

    print("-" * 70)
    print("\nObservation:")
    print("EFT produces the lowest makespan and highest resource utilization because")
    print("it takes VM processing speed into account when assigning tasks.\n")


if __name__ == "__main__":
    main()
