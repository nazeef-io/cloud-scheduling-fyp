"""Unit tests for Metrics Evaluator."""

import unittest
from src.models.task import Task
from src.models.datacenter import Datacenter
from src.algorithms.fcfs import FCFSScheduler
from src.algorithms.sjf import SJFScheduler
from src.algorithms.eft import EFTScheduler
from src.metrics.evaluator import MetricsEvaluator


class TestMetricsEvaluator(unittest.TestCase):
    def setUp(self):
        self.custom_dc = Datacenter(vm_specs={"VM1": 100, "VM2": 200, "VM3": 500})
        self.tasks = [
            Task("t0", task_length=1000),
            Task("t1", task_length=500),
            Task("t2", task_length=2000),
        ]

    def test_fcfs_metrics_hand_calculated(self):
        scheduler = FCFSScheduler()
        scheduled_tasks, dc = scheduler.schedule(self.tasks, self.custom_dc)
        metrics = MetricsEvaluator.evaluate("FCFS", scheduled_tasks, dc)

        # Expected:
        # Makespan = 10.0s
        # Total busy time = 10.0 + 2.5 + 4.0 = 16.5s
        # Utilization = 16.5 / (3 * 10.0) * 100 = 55.0%
        # Throughput = 3 / 10.0 = 0.3 tasks/s
        self.assertAlmostEqual(metrics.makespan_seconds, 10.0)
        self.assertAlmostEqual(metrics.resource_utilization_percent, 55.0)
        self.assertAlmostEqual(metrics.throughput_tasks_per_sec, 0.3)

    def test_sjf_metrics_hand_calculated(self):
        scheduler = SJFScheduler()
        scheduled_tasks, dc = scheduler.schedule(self.tasks, self.custom_dc)
        metrics = MetricsEvaluator.evaluate("SJF", scheduled_tasks, dc)

        # Expected:
        # Makespan = 5.0s
        # Total busy time = 5.0 + 5.0 + 4.0 = 14.0s
        # Utilization = 14.0 / (3 * 5.0) * 100 = 93.333%
        # Throughput = 3 / 5.0 = 0.6 tasks/s
        self.assertAlmostEqual(metrics.makespan_seconds, 5.0)
        self.assertAlmostEqual(metrics.resource_utilization_percent, 93.333333333, places=4)
        self.assertAlmostEqual(metrics.throughput_tasks_per_sec, 0.6)

    def test_eft_metrics_hand_calculated(self):
        scheduler = EFTScheduler()
        scheduled_tasks, dc = scheduler.schedule(self.tasks, self.custom_dc)
        metrics = MetricsEvaluator.evaluate("EFT", scheduled_tasks, dc)

        # Expected:
        # Makespan = 6.0s
        # Total busy time = 0.0 + 2.5 + 6.0 = 8.5s
        # Utilization = 8.5 / (3 * 6.0) * 100 = 47.222%
        # Throughput = 3 / 6.0 = 0.5 tasks/s
        self.assertAlmostEqual(metrics.makespan_seconds, 6.0)
        self.assertAlmostEqual(metrics.resource_utilization_percent, 47.222222222, places=4)
        self.assertAlmostEqual(metrics.throughput_tasks_per_sec, 0.5)

    def test_metrics_sanity_checks(self):
        dc = Datacenter()
        tasks = [Task(f"t_{i}", 40000 + i * 1000) for i in range(50)]
        scheduled, finished_dc = EFTScheduler().schedule(tasks, dc)
        metrics = MetricsEvaluator.evaluate("EFT", scheduled, finished_dc)

        self.assertGreater(metrics.makespan_seconds, 0)
        self.assertGreaterEqual(metrics.resource_utilization_percent, 0.0)
        self.assertLessEqual(metrics.resource_utilization_percent, 100.0)
        self.assertGreater(metrics.throughput_tasks_per_sec, 0.0)
        self.assertEqual(metrics.task_count, 50)
        self.assertIn("VM1", metrics.vm_utilization_breakdown)
        self.assertIn("VM10", metrics.vm_utilization_breakdown)


if __name__ == "__main__":
    unittest.main()
