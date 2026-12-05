"""GoCJ Dataset Loader and Validation Module.

Parses Google Cloud Jobs (GoCJ) dataset files into validated Task instances.
Provides robust data validation, descriptive statistics, and reproducible sampling.
"""

import os
import logging
import statistics
import random
from pathlib import Path
from typing import List, Dict, Any, Optional, Union

from src.config import DATA_DIR, RANDOM_SEED, DEFAULT_ARRIVAL_TIME
from src.models.task import Task

logger = logging.getLogger(__name__)


class DatasetValidationError(Exception):
    """Raised when dataset fails validation rules."""
    pass


class GoCJLoader:
    """Loads and validates tasks from the GoCJ dataset."""

    @staticmethod
    def get_benchmark_filepath(task_count: int, data_dir: Optional[Path] = None) -> Path:
        """Resolve path to official GoCJ benchmark file."""
        base_dir = data_dir if data_dir is not None else DATA_DIR
        return base_dir / f"GoCJ_Dataset_{task_count}.txt"

    @classmethod
    def load_tasks(
        cls,
        task_count: int,
        mode: str = "benchmark",
        data_dir: Optional[Path] = None,
        seed: int = RANDOM_SEED,
    ) -> List[Task]:
        """Load and validate Task objects for the requested task count.

        Args:
            task_count: Number of tasks required (e.g., 100, 200, ..., 1000).
            mode: Loading strategy:
                - 'benchmark': Load dedicated 'GoCJ_Dataset_<task_count>.txt' file.
                - 'sequential': Take first N tasks from 'GoCJ_Dataset_1000.txt'.
                - 'random': Deterministically sample N tasks from 'GoCJ_Dataset_1000.txt'.
            data_dir: Directory containing GoCJ text files (defaults to src.config.DATA_DIR).
            seed: Random seed for deterministic reproducibility.

        Returns:
            List of validated Task objects.
        """
        if task_count <= 0:
            raise ValueError(f"Task count must be a positive integer, got {task_count}")

        base_dir = data_dir if data_dir is not None else DATA_DIR

        if mode == "benchmark":
            filepath = cls.get_benchmark_filepath(task_count, base_dir)
            if not filepath.exists():
                raise FileNotFoundError(
                    f"Benchmark file not found: {filepath}. "
                    f"Verify data directory or use mode='sequential' / mode='random'."
                )
            raw_lengths = cls._read_file(filepath)
            if len(raw_lengths) < task_count:
                raise DatasetValidationError(
                    f"File {filepath.name} contains {len(raw_lengths)} tasks, fewer than requested {task_count}."
                )
            selected_lengths = raw_lengths[:task_count]

        elif mode in ("sequential", "random"):
            master_file = base_dir / "GoCJ_Dataset_1000.txt"
            if not master_file.exists():
                raise FileNotFoundError(f"Master dataset file not found: {master_file}")
            raw_lengths = cls._read_file(master_file)

            if task_count > len(raw_lengths):
                raise DatasetValidationError(
                    f"Requested {task_count} tasks exceeds master dataset size ({len(raw_lengths)})."
                )

            if mode == "sequential":
                selected_lengths = raw_lengths[:task_count]
            else:
                rng = random.Random(seed)
                selected_lengths = rng.sample(raw_lengths, task_count)
        else:
            raise ValueError(f"Unknown loading mode: '{mode}'. Must be 'benchmark', 'sequential', or 'random'.")

        tasks = cls._create_tasks(selected_lengths)
        logger.info(
            f"Successfully loaded {len(tasks)} tasks using mode='{mode}' "
            f"(Min: {min(selected_lengths)} MI, Max: {max(selected_lengths)} MI)"
        )
        return tasks

    @classmethod
    def load_custom_file(
        cls,
        filepath: Union[str, Path],
        task_count: Optional[int] = None,
    ) -> List[Task]:
        """Load and validate tasks from an arbitrary user-uploaded file (.txt or .csv).

        Args:
            filepath: Path to the custom workload file.
            task_count: Optional limit on the number of tasks to load (defaults to all).

        Returns:
            List of validated Task objects.
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Custom dataset file not found: {path}")

        ext = path.suffix.lower()
        if ext == ".csv":
            raw_lengths = cls._read_csv_file(path)
        else:
            raw_lengths = cls._read_file(path)

        if not raw_lengths:
            raise DatasetValidationError(f"No valid task records extracted from {path.name}")

        if task_count is not None and task_count > 0:
            selected_lengths = raw_lengths[:task_count]
        else:
            selected_lengths = raw_lengths

        tasks = cls._create_tasks(selected_lengths)
        logger.info(
            f"Successfully loaded {len(tasks)} custom tasks from {path.name} "
            f"(Min: {min(selected_lengths):.1f} MI, Max: {max(selected_lengths):.1f} MI)"
        )
        return tasks

    @staticmethod
    def _read_csv_file(filepath: Path) -> List[float]:
        """Read and validate workload values from a CSV file."""
        import csv

        lengths: List[float] = []
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = [r for r in reader if r and any(cell.strip() for cell in r)]

        if not rows:
            raise DatasetValidationError(f"CSV file is empty: {filepath.name}")

        # Check for header row
        header = [c.strip().lower() for c in rows[0]]
        target_col_idx = 0
        has_header = False

        candidate_cols = ["task_length", "length", "workload", "mi", "instructions", "size", "task_size", "length_mi"]
        for col_name in candidate_cols:
            if col_name in header:
                target_col_idx = header.index(col_name)
                has_header = True
                break

        if not has_header:
            # Test if first row contains non-numeric strings
            try:
                float(rows[0][0].strip())
            except ValueError:
                has_header = True
                target_col_idx = 0

        data_rows = rows[1:] if has_header else rows
        if not data_rows:
            raise DatasetValidationError(f"CSV file contains only a header with no data: {filepath.name}")

        line_num = 1 if has_header else 0
        for row in data_rows:
            line_num += 1
            if target_col_idx >= len(row):
                continue
            val_str = row[target_col_idx].strip()
            if not val_str:
                continue

            try:
                val = float(val_str)
            except ValueError:
                raise DatasetValidationError(
                    f"Invalid non-numeric value '{val_str}' at line {line_num} in {filepath.name}"
                )

            if val <= 0:
                raise DatasetValidationError(
                    f"Non-positive task length {val} at line {line_num} in {filepath.name}"
                )

            lengths.append(val)

        return lengths

    @staticmethod
    def _read_file(filepath: Path) -> List[float]:
        """Read and validate integers from file."""
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        lengths: List[float] = []
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            raise DatasetValidationError(f"File is empty: {filepath}")

        line_num = 0
        for raw_line in lines:
            line_num += 1
            line = raw_line.strip()
            if not line:
                continue  # skip empty lines

            try:
                val = float(line)
            except ValueError:
                raise DatasetValidationError(
                    f"Invalid non-numeric value '{line}' at line {line_num} in {filepath.name}"
                )

            if val <= 0:
                raise DatasetValidationError(
                    f"Non-positive task length {val} at line {line_num} in {filepath.name}"
                )

            lengths.append(val)

        if not lengths:
            raise DatasetValidationError(f"No valid task records found in {filepath.name}")

        return lengths

    @staticmethod
    def _create_tasks(lengths: List[float]) -> List[Task]:
        """Convert float lengths to Task objects with zero-indexed IDs."""
        tasks: List[Task] = []
        for idx, length in enumerate(lengths):
            task_id = f"task_{idx}"
            tasks.append(
                Task(
                    task_id=task_id,
                    task_length=length,
                    arrival_time=DEFAULT_ARRIVAL_TIME,
                )
            )
        return tasks

    @staticmethod
    def compute_statistics(tasks: List[Task]) -> Dict[str, Any]:
        """Compute statistical properties of a task list."""
        if not tasks:
            return {
                "count": 0,
                "min_mi": 0.0,
                "max_mi": 0.0,
                "mean_mi": 0.0,
                "median_mi": 0.0,
                "std_mi": 0.0,
            }

        lengths = [t.task_length for t in tasks]
        return {
            "count": len(lengths),
            "min_mi": min(lengths),
            "max_mi": max(lengths),
            "mean_mi": statistics.mean(lengths),
            "median_mi": statistics.median(lengths),
            "std_mi": statistics.stdev(lengths) if len(lengths) > 1 else 0.0,
        }
