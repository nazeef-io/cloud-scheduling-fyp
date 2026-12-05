"""Unit tests for FCFS Scheduling Algorithm."""

import unittest
from src.models.task import Task
from src.models.datacenter import Datacenter
from src.algorithms.fcfs import FCFSScheduler


class TestFCFSScheduler(unittest.TestCase):
    def setUp(self):
        # 3 VMs with known capacities
        self.custom_dc = Datacenter(vm_specs={"VM1": 100, "VM2": 200, "VM3": 500})
        self.tasks = [
            Task("t0", task_length=1000),  # Arrival 0
            Task("t1", task_length=500),   # Arrival 0
            Task("t2", task_length=2000),  # Arrival 0
        ]
        self.scheduler = FCFSScheduler()

    def test_fcfs_hand_calculated_trace(self):
        scheduled_tasks, dc = self.scheduler.schedule(self.tasks, self.custom_dc)

        # Expected mappings
        # t0 -> VM1: ET = 1000/100 = 10.0s, start=0.0, finish=10.0s
        # t1 -> VM2: ET = 500/200 = 2.5s, start=0.0, finish=2.5s
        # t2 -> VM3: ET = 2000/500 = 4.0s, start=0.0, finish=4.0s
        task_map = {t.task_id: t for t in scheduled_tasks}

        self.assertEqual(task_map["t0"].assigned_vm, "VM1")
        self.assertAlmostEqual(task_map["t0"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t0"].execution_time, 10.0)
        self.assertAlmostEqual(task_map["t0"].finish_time, 10.0)

        self.assertEqual(task_map["t1"].assigned_vm, "VM2")
        self.assertAlmostEqual(task_map["t1"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t1"].execution_time, 2.5)
        self.assertAlmostEqual(task_map["t1"].finish_time, 2.5)

        self.assertEqual(task_map["t2"].assigned_vm, "VM3")
        self.assertAlmostEqual(task_map["t2"].start_time, 0.0)
        self.assertAlmostEqual(task_map["t2"].execution_time, 4.0)
        self.assertAlmostEqual(task_map["t2"].finish_time, 4.0)

    def test_fcfs_on_table_5_datacenter(self):
        default_dc = Datacenter()
        tasks = [Task(f"t_{i}", 40000) for i in range(20)]
        scheduled, dc = self.scheduler.schedule(tasks, default_dc)
        self.assertEqual(len(scheduled), 20)
        for t in scheduled:
            self.assertTrue(t.is_scheduled)


if __name__ == "__main__":
    unittest.main()
