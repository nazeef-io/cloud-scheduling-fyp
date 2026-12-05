"""Unit tests for GoCJ Dataset Loader."""

import unittest
import tempfile
from pathlib import Path
from src.dataset.loader import GoCJLoader, DatasetValidationError
from src.config import DEFAULT_TASK_COUNTS


class TestGoCJLoader(unittest.TestCase):
    def test_load_all_benchmark_task_counts(self):
        """Verify that all default task counts (100 to 1000) load properly."""
        for count in DEFAULT_TASK_COUNTS:
            tasks = GoCJLoader.load_tasks(task_count=count, mode="benchmark")
            self.assertEqual(len(tasks), count)
            self.assertEqual(tasks[0].task_id, "task_0")
            self.assertEqual(tasks[-1].task_id, f"task_{count-1}")
            for t in tasks:
                self.assertGreater(t.task_length, 0)
                self.assertEqual(t.arrival_time, 0.0)

    def test_dataset_statistics(self):
        """Verify summary statistics for 100 tasks."""
        tasks = GoCJLoader.load_tasks(task_count=100, mode="benchmark")
        stats = GoCJLoader.compute_statistics(tasks)
        self.assertEqual(stats["count"], 100)
        self.assertGreaterEqual(stats["min_mi"], 15000)
        self.assertLessEqual(stats["max_mi"], 900000)
        self.assertGreater(stats["mean_mi"], 0)
        self.assertGreater(stats["median_mi"], 0)

    def test_sequential_mode(self):
        """Verify sequential sampling from the 1000-task master file."""
        tasks_seq = GoCJLoader.load_tasks(task_count=50, mode="sequential")
        self.assertEqual(len(tasks_seq), 50)

    def test_random_mode_reproducibility(self):
        """Verify identical results with same random seed."""
        tasks_run1 = GoCJLoader.load_tasks(task_count=100, mode="random", seed=42)
        tasks_run2 = GoCJLoader.load_tasks(task_count=100, mode="random", seed=42)
        lengths1 = [t.task_length for t in tasks_run1]
        lengths2 = [t.task_length for t in tasks_run2]
        self.assertEqual(lengths1, lengths2)

    def test_invalid_task_count(self):
        """Verify error when task count is zero or negative."""
        with self.assertRaises(ValueError):
            GoCJLoader.load_tasks(task_count=0)
        with self.assertRaises(ValueError):
            GoCJLoader.load_tasks(task_count=-10)

    def test_file_not_found(self):
        """Verify FileNotFoundError when directory does not contain benchmark file."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            with self.assertRaises(FileNotFoundError):
                GoCJLoader.load_tasks(task_count=100, mode="benchmark", data_dir=Path(tmp_dir))

    def test_corrupted_empty_file(self):
        """Verify DatasetValidationError on empty file."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            empty_file = Path(tmp_dir) / "GoCJ_Dataset_100.txt"
            empty_file.write_text("")
            with self.assertRaises(DatasetValidationError):
                GoCJLoader.load_tasks(task_count=100, mode="benchmark", data_dir=Path(tmp_dir))

    def test_corrupted_non_numeric_file(self):
        """Verify DatasetValidationError on non-numeric value."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "GoCJ_Dataset_3.txt"
            bad_file.write_text("1000\nINVALID_STRING\n2000\n")
            with self.assertRaises(DatasetValidationError):
                GoCJLoader.load_tasks(task_count=3, mode="benchmark", data_dir=Path(tmp_dir))

    def test_load_custom_text_file(self):
        """Verify custom .txt file loading."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            custom_txt = Path(tmp_dir) / "my_workload.txt"
            custom_txt.write_text("50000\n120000\n75000\n250000\n")
            tasks = GoCJLoader.load_custom_file(custom_txt)
            self.assertEqual(len(tasks), 4)
            self.assertEqual(tasks[0].task_length, 50000.0)
            self.assertEqual(tasks[3].task_length, 250000.0)

    def test_load_custom_csv_file_with_header(self):
        """Verify custom .csv file loading with column header."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            custom_csv = Path(tmp_dir) / "tasks.csv"
            custom_csv.write_text("task_id,task_length,priority\n1,60000,high\n2,180000,low\n3,95000,medium\n")
            tasks = GoCJLoader.load_custom_file(custom_csv)
            self.assertEqual(len(tasks), 3)
            self.assertEqual(tasks[0].task_length, 60000.0)
            self.assertEqual(tasks[1].task_length, 180000.0)
            self.assertEqual(tasks[2].task_length, 95000.0)

    def test_load_custom_csv_file_without_header(self):
        """Verify custom .csv file loading without header."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            custom_csv = Path(tmp_dir) / "raw.csv"
            custom_csv.write_text("45000\n90000\n135000\n")
            tasks = GoCJLoader.load_custom_file(custom_csv)
            self.assertEqual(len(tasks), 3)
            self.assertEqual(tasks[0].task_length, 45000.0)

    def test_load_custom_file_with_task_limit(self):
        """Verify slicing first N tasks from a custom file."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            custom_txt = Path(tmp_dir) / "bulk.txt"
            custom_txt.write_text("\n".join(str(i * 10000) for i in range(1, 21)))
            tasks = GoCJLoader.load_custom_file(custom_txt, task_count=5)
            self.assertEqual(len(tasks), 5)
            self.assertEqual(tasks[-1].task_length, 50000.0)

    def test_load_custom_file_missing(self):
        """Verify FileNotFoundError on non-existent custom dataset."""
        with self.assertRaises(FileNotFoundError):
            GoCJLoader.load_custom_file("non_existent_file_12345.txt")

    def test_load_custom_file_invalid_value(self):
        """Verify DatasetValidationError on non-numeric workload."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_csv = Path(tmp_dir) / "bad.csv"
            bad_csv.write_text("task_length\n50000\nNOT_A_NUMBER\n")
            with self.assertRaises(DatasetValidationError):
                GoCJLoader.load_custom_file(bad_csv)

    def test_load_custom_file_negative_value(self):
        """Verify DatasetValidationError on zero or negative workload."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_txt = Path(tmp_dir) / "negative.txt"
            bad_txt.write_text("50000\n-200\n10000\n")
            with self.assertRaises(DatasetValidationError):
                GoCJLoader.load_custom_file(bad_txt)


if __name__ == "__main__":
    unittest.main()

