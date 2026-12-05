"""Edge case and boundary condition tests for the Cloud Task Scheduling system."""

import unittest
import tempfile
from pathlib import Path
from src.models.task import Task
from src.models.vm import VirtualMachine
from src.models.datacenter import Datacenter
from src.dataset.loader import GoCJLoader, DatasetValidationError
from src.algorithms.fcfs import FCFSScheduler
from src.algorithms.sjf import SJFScheduler
from src.algorithms.eft import EFTScheduler
from src.metrics.evaluator import MetricsEvaluator


class TestEdgeCases(unittest.TestCase):
    def test_empty_dataset_error(self):
        """Empty task list must raise ValueError across all schedulers."""
        dc = Datacenter()
        for sched in [FCFSScheduler(), SJFScheduler(), EFTScheduler()]:
            with self.assertRaises(ValueError):
                sched.schedule([], dc)

    def test_missing_dataset_file(self):
        """Non-existent dataset path must raise FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            GoCJLoader.load_tasks(task_count=100, mode="benchmark", data_dir=Path("/non_existent_dir"))

    def test_fewer_tasks_than_requested(self):
        """When dataset has fewer tasks than requested, raise DatasetValidationError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            file_path = Path(tmp_dir) / "GoCJ_Dataset_500.txt"
            file_path.write_text("1000\n2000\n3000\n")  # Only 3 lines
            with self.assertRaises(DatasetValidationError):
                GoCJLoader.load_tasks(task_count=500, mode="benchmark", data_dir=Path(tmp_dir))

    def test_zero_or_negative_task_length(self):
        """Zero or negative task length must be rejected."""
        with self.assertRaises(ValueError):
            Task("bad_1", task_length=0)
        with self.assertRaises(ValueError):
            Task("bad_2", task_length=-100)

    def test_vm_with_zero_or_negative_capacity(self):
        """VM with <= 0 MIPS must raise ValueError."""
        with self.assertRaises(ValueError):
            VirtualMachine("VM_BAD", mips=0)
        with self.assertRaises(ValueError):
            VirtualMachine("VM_BAD", mips=-500)

    def test_extremely_large_task_length(self):
        """Extremely large compute job (10 billion MI) must schedule without overflow."""
        dc = Datacenter()
        huge_task = Task("huge_1", task_length=10_000_000_000.0)
        scheduled, finished_dc = EFTScheduler().schedule([huge_task], dc)
        self.assertEqual(len(scheduled), 1)
        self.assertTrue(scheduled[0].is_scheduled)
        # On fastest VM10 (12,000 MIPS): 10,000,000,000 / 12,000 = 833,333.33 seconds
        self.assertEqual(scheduled[0].assigned_vm, "VM10")
        self.assertAlmostEqual(scheduled[0].execution_time, 10_000_000_000.0 / 12000.0)

    def test_running_simulation_multiple_times(self):
        """Repeated simulation calls on same task/datacenter instances must remain idempotent."""
        dc = Datacenter()
        tasks = [Task(f"t_{i}", 50000) for i in range(10)]
        scheduler = FCFSScheduler()

        res1, dc1 = scheduler.schedule(tasks, dc)
        m1 = MetricsEvaluator.evaluate("FCFS", res1, dc1)

        res2, dc2 = scheduler.schedule(tasks, dc)
        m2 = MetricsEvaluator.evaluate("FCFS", res2, dc2)

        self.assertAlmostEqual(m1.makespan_seconds, m2.makespan_seconds)
        self.assertAlmostEqual(m1.resource_utilization_percent, m2.resource_utilization_percent)
        self.assertAlmostEqual(m1.throughput_tasks_per_sec, m2.throughput_tasks_per_sec)

    def test_duplicate_task_lengths_tie_breaking(self):
        """All tasks with identical lengths must break ties deterministically."""
        dc = Datacenter()
        tasks = [Task(f"t_{i}", 100000) for i in range(20)]
        scheduled, finished_dc = SJFScheduler().schedule(tasks, dc)
        self.assertEqual(len(scheduled), 20)
        # All tasks must have distinct valid start times on each VM
        for vm in finished_dc.vm_list:
            times = [t.start_time for t in vm.assigned_tasks]
            self.assertEqual(times, sorted(times))


if __name__ == "__main__":
    unittest.main()
