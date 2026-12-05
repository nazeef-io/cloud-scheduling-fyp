"""Unit tests for SJF Scheduling Algorithm."""

import unittest
from src.models.task import Task
from src.models.datacenter import Datacenter
from src.algorithms.sjf import SJFScheduler


class TestSJFScheduler(unittest.TestCase):
    def setUp(self):
        # 3 VMs with known capacities
        self.custom_dc = Datacenter(vm_specs={"VM1": 100, "VM2": 200, "VM3": 500})
        self.tasks = [
            Task("t0", task_length=1000),  # 2nd shortest
            Task("t1", task_length=500),   # 1st shortest
            Task("t2", task_length=2000),  # 3rd shortest
        ]
        self.scheduler = SJFScheduler()

    def test_sjf_hand_calculated_trace(self):
        scheduled_tasks, dc = self.scheduler.schedule(self.tasks, self.custom_dc)

        # Expected mappings
        # Sorted order: t1 (500), t0 (1000), t2 (2000)
        # t1 -> VM1 (earliest at t=0): ET = 500/100 = 5.0s, start=0.0, finish=5.0s, VM1 avail=5.0s
        # t0 -> VM2 (earliest at t=0): ET = 1000/200 = 5.0s, start=0.0, finish=5.0s, VM2 avail=5.0s
        # t2 -> VM3 (earliest at t=0): ET = 2000/500 = 4.0s, start=0.0, finish=4.0s, VM3 avail=4.0s
        task_map = {t.task_id: t for t in scheduled_tasks}

        self.assertEqual(task_map["t1"].assigned_vm, "VM1")
        self.assertAlmostEqual(task_map["t1"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t1"].execution_time, 5.0)
        self.assertAlmostEqual(task_map["t1"].finish_time, 5.0)

        self.assertEqual(task_map["t0"].assigned_vm, "VM2")
        self.assertAlmostEqual(task_map["t0"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t0"].execution_time, 5.0)
        self.assertAlmostEqual(task_map["t0"].finish_time, 5.0)

        self.assertEqual(task_map["t2"].assigned_vm, "VM3")
        self.assertAlmostEqual(task_map["t2"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t2"].execution_time, 4.0)
        self.assertAlmostEqual(task_map["t2"].finish_time, 4.0)

    def test_sjf_on_table_5_datacenter(self):
        default_dc = Datacenter()
        tasks = [Task(f"t_{i}", 40000 + i * 1000) for i in range(20)]
        scheduled, dc = self.scheduler.schedule(tasks, default_dc)
        self.assertEqual(len(scheduled), 20)
        for t in scheduled:
            self.assertTrue(t.is_scheduled)


if __name__ == "__main__":
    unittest.main()
