"""Experiment Runner and Results Storage Engine.

Automates the execution of scheduling algorithms across GoCJ workloads,
computes metrics, and saves structured CSV results and task-level schedules.
"""

import argparse
import csv
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Union

try:
    import pandas as pd
except ImportError:
    pd = None

from src.config import (
    DEFAULT_TASK_COUNTS,
    SUPPORTED_ALGORITHMS,
    RESULTS_DIR,
    RANDOM_SEED,
)
from src.dataset.loader import GoCJLoader
from src.models.datacenter import Datacenter
from src.algorithms.fcfs import FCFSScheduler
from src.algorithms.sjf import SJFScheduler
from src.algorithms.eft import EFTScheduler
from src.algorithms.base import BaseScheduler
from src.metrics.evaluator import MetricsEvaluator, SimulationMetrics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("ExperimentRunner")


class ExperimentRunner:
    """Orchestrates reproducible batch scheduling experiments."""

    ALGORITHM_MAP = {
        "FCFS": FCFSScheduler,
        "SJF": SJFScheduler,
        "EFT": EFTScheduler,
    }

    def __init__(
        self,
        task_counts: Optional[List[int]] = None,
        algorithms: Optional[List[str]] = None,
        mode: str = "benchmark",
        seed: int = RANDOM_SEED,
    ):
        self.task_counts = task_counts if task_counts is not None else DEFAULT_TASK_COUNTS
        self.algorithms = algorithms if algorithms is not None else SUPPORTED_ALGORITHMS
        self.mode = mode
        self.seed = seed
        self.datacenter = Datacenter()
        self.results: List[SimulationMetrics] = []
        self.task_schedules: List[Dict[str, Any]] = []

    def run_all(self, save_task_details: bool = True) -> pd.DataFrame:
        """Run all designated algorithms across all designated task counts."""
        logger.info(
            f"Starting simulation batch: {len(self.task_counts)} workload sizes "
            f"x {len(self.algorithms)} algorithms."
        )
        self.results.clear()
        self.task_schedules.clear()

        for count in self.task_counts:
            logger.info(f"--- Processing Workload: {count} Tasks (Mode: {self.mode}) ---")
            raw_tasks = GoCJLoader.load_tasks(
                task_count=count,
                mode=self.mode,
                seed=self.seed,
            )

            for algo_name in self.algorithms:
                if algo_name not in self.ALGORITHM_MAP:
                    raise ValueError(f"Unknown algorithm '{algo_name}'. Available: {list(self.ALGORITHM_MAP.keys())}")

                scheduler: BaseScheduler = self.ALGORITHM_MAP[algo_name]()
                logger.info(f"Executing {algo_name} on {count} tasks...")

                scheduled_tasks, scheduled_dc = scheduler.schedule(raw_tasks, self.datacenter)

                metrics = MetricsEvaluator.evaluate(
                    algorithm_name=algo_name,
                    tasks=scheduled_tasks,
                    datacenter=scheduled_dc,
                    algorithm_execution_time=scheduler.algorithm_execution_time_seconds,
                )
                self.results.append(metrics)

                logger.info(
                    f"[{algo_name} | {count} Tasks] -> Makespan: {metrics.makespan_seconds:.2f}s | "
                    f"Utilization: {metrics.resource_utilization_percent:.2f}% | "
                    f"Throughput: {metrics.throughput_tasks_per_sec:.4f} tasks/s"
                )

                if save_task_details:
                    for t in scheduled_tasks:
                        record = t.to_dict()
                        record["algorithm"] = algo_name
                        record["workload_size"] = count
                        self.task_schedules.append(record)

        df_results = self.save_results()
        if save_task_details:
            self.save_task_schedules()

        return df_results

    def run_custom_file(
        self,
        filepath: Union[str, Path],
        task_count: Optional[int] = None,
        save_task_details: bool = True,
    ) -> Any:
        """Run all designated algorithms on an arbitrary user-provided dataset file."""
        logger.info(f"Loading custom dataset from: {filepath}")
        raw_tasks = GoCJLoader.load_custom_file(filepath, task_count=task_count)
        count = len(raw_tasks)

        self.results.clear()
        self.task_schedules.clear()

        for algo_name in self.algorithms:
            if algo_name not in self.ALGORITHM_MAP:
                raise ValueError(f"Unknown algorithm '{algo_name}'. Available: {list(self.ALGORITHM_MAP.keys())}")

            scheduler: BaseScheduler = self.ALGORITHM_MAP[algo_name]()
            logger.info(f"Executing {algo_name} on {count} custom tasks...")

            scheduled_tasks, scheduled_dc = scheduler.schedule(raw_tasks, self.datacenter)

            metrics = MetricsEvaluator.evaluate(
                algorithm_name=algo_name,
                tasks=scheduled_tasks,
                datacenter=scheduled_dc,
                algorithm_execution_time=scheduler.algorithm_execution_time_seconds,
            )
            self.results.append(metrics)

            logger.info(
                f"[{algo_name} | Custom ({count} Tasks)] -> Makespan: {metrics.makespan_seconds:.2f}s | "
                f"Utilization: {metrics.resource_utilization_percent:.2f}% | "
                f"Throughput: {metrics.throughput_tasks_per_sec:.4f} tasks/s"
            )

            if save_task_details:
                for t in scheduled_tasks:
                    record = t.to_dict()
                    record["algorithm"] = algo_name
                    record["workload_size"] = count
                    self.task_schedules.append(record)

        df_results = self.save_results()
        if save_task_details:
            self.save_task_schedules()

        return df_results

    def save_results(self, output_path: Optional[Path] = None) -> Any:
        """Persist aggregated experiment metrics to CSV."""
        path = output_path if output_path is not None else RESULTS_DIR / "experiment_results.csv"
        path.parent.mkdir(parents=True, exist_ok=True)

        records = [m.to_dict() for m in self.results]
        if records:
            fieldnames = list(records[0].keys())
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(records)

        logger.info(f"Saved aggregated experiment results to: {path}")
        if pd is not None:
            return pd.DataFrame(records)
        return records

    def save_task_schedules(self, output_path: Optional[Path] = None) -> None:
        """Persist detailed task-level scheduling decisions to CSV."""
        if not self.task_schedules:
            logger.warning("No task schedules to save.")
            return

        path = output_path if output_path is not None else RESULTS_DIR / "task_schedules.csv"
        path.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = list(self.task_schedules[0].keys())
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.task_schedules)

        logger.info(f"Saved detailed task schedules ({len(self.task_schedules)} rows) to: {path}")


def main():
    parser = argparse.ArgumentParser(description="Cloud Task Scheduling Experiment Runner")
    parser.add_argument(
        "--tasks",
        type=int,
        nargs="+",
        default=DEFAULT_TASK_COUNTS,
        help="List of task counts to evaluate (e.g., --tasks 100 500 1000)",
    )
    parser.add_argument(
        "--algorithms",
        type=str,
        nargs="+",
        default=SUPPORTED_ALGORITHMS,
        help="List of algorithms to evaluate (e.g., --algorithms FCFS SJF EFT)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="benchmark",
        choices=["benchmark", "sequential", "random"],
        help="GoCJ dataset loading mode",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=RANDOM_SEED,
        help="Random seed for sampling reproducibility",
    )
    parser.add_argument(
        "--save-schedules",
        action="store_true",
        default=True,
        help="Save task-level scheduling CSV",
    )
    parser.add_argument(
        "--custom-file",
        type=str,
        default=None,
        help="Path to custom dataset file (.txt or .csv) to execute instead of GoCJ benchmarks",
    )
    parser.add_argument(
        "--task-count",
        type=int,
        default=None,
        help="Optional task count limit for custom file evaluation",
    )
    parser.add_argument(
        "--plot",
        action="store_true",
        help="Automatically generate comparison plots after experiment",
    )

    args = parser.parse_args()

    runner = ExperimentRunner(
        task_counts=args.tasks,
        algorithms=args.algorithms,
        mode=args.mode,
        seed=args.seed,
    )
    if args.custom_file:
        limit = args.task_count
        if limit is None and args.tasks != DEFAULT_TASK_COUNTS and len(args.tasks) == 1:
            limit = args.tasks[0]
        df = runner.run_custom_file(args.custom_file, task_count=limit, save_task_details=args.save_schedules)
    else:
        df = runner.run_all(save_task_details=args.save_schedules)
    print("\n--- Summary of Results ---")
    if pd is not None and hasattr(df, "to_string"):
        print(df.to_string(index=False))
    else:
        for row in df:
            print(f"{row['algorithm']:<6} | {row['task_count']:<5} | Makespan: {row['makespan']:>9.2f}s | Util: {row['resource_utilization']:>6.2f}% | Throughput: {row['throughput']:>8.4f} t/s")

    if args.plot:
        from src.visualization.plots import generate_all_plots
        generate_all_plots(df)


if __name__ == "__main__":
    main()
