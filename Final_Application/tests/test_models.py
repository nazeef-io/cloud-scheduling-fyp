"""Unit tests for Core Models (Task, VirtualMachine, Datacenter)."""

import unittest
from src.models.task import Task
from src.models.vm import VirtualMachine
from src.models.datacenter import Datacenter
from src.config import TABLE_5_VM_SPECS, TOTAL_DATACENTER_MIPS


class TestTaskModel(unittest.TestCase):
    def test_valid_task_creation(self):
        t = Task(task_id="task_1", task_length=120000.0)
        self.assertEqual(t.task_id, "task_1")
        self.assertEqual(t.task_length, 120000.0)
        self.assertEqual(t.arrival_time, 0.0)
        self.assertIsNone(t.start_time)
        self.assertFalse(t.is_scheduled)

    def test_invalid_task_length(self):
        with self.assertRaises(ValueError):
            Task(task_id="bad_1", task_length=0)
        with self.assertRaises(ValueError):
            Task(task_id="bad_2", task_length=-500)

    def test_task_reset(self):
        t = Task(task_id="t1", task_length=1000)
        t.start_time = 0.0
        t.finish_time = 2.0
        t.execution_time = 2.0
        t.assigned_vm = "VM1"
        self.assertTrue(t.is_scheduled)
        t.reset()
        self.assertFalse(t.is_scheduled)
        self.assertIsNone(t.assigned_vm)


class TestVMModel(unittest.TestCase):
    def test_vm_creation_and_mips(self):
        vm = VirtualMachine(vm_id="VM1", mips=400)
        self.assertEqual(vm.vm_id, "VM1")
        self.assertEqual(vm.mips, 400.0)
        self.assertEqual(vm.available_time, 0.0)
        self.assertEqual(vm.busy_time, 0.0)

    def test_vm_invalid_mips(self):
        with self.assertRaises(ValueError):
            VirtualMachine(vm_id="bad_vm", mips=0)

    def test_execution_time_calculation(self):
        # 120,000 MI on 1,200 MIPS = 100.0 seconds
        vm = VirtualMachine(vm_id="VM6", mips=1200)
        t = Task(task_id="t1", task_length=120000)
        et = vm.calculate_execution_time(t)
        self.assertAlmostEqual(et, 100.0)

    def test_task_assignment(self):
        vm = VirtualMachine(vm_id="VM10", mips=12000)
        t1 = Task(task_id="t1", task_length=120000)  # 10s
        t2 = Task(task_id="t2", task_length=240000)  # 20s

        vm.assign_task(t1)
        self.assertAlmostEqual(t1.start_time, 0.0)
        self.assertAlmostEqual(t1.execution_time, 10.0)
        self.assertAlmostEqual(t1.finish_time, 10.0)
        self.assertEqual(t1.assigned_vm, "VM10")
        self.assertAlmostEqual(vm.available_time, 10.0)

        vm.assign_task(t2)
        self.assertAlmostEqual(t2.start_time, 10.0)
        self.assertAlmostEqual(t2.execution_time, 20.0)
        self.assertAlmostEqual(t2.finish_time, 30.0)
        self.assertAlmostEqual(vm.available_time, 30.0)
        self.assertAlmostEqual(vm.busy_time, 30.0)
        self.assertEqual(vm.task_count, 2)


class TestDatacenterModel(unittest.TestCase):
    def test_table_5_datacenter_creation(self):
        dc = Datacenter()
        self.assertEqual(dc.vm_count, 10)
        self.assertEqual(dc.total_capacity_mips, TOTAL_DATACENTER_MIPS)
        self.assertEqual(dc.total_capacity_mips, 32340)

        # Verify individual MIPS from Table 5
        for vm_id, expected_mips in TABLE_5_VM_SPECS.items():
            vm = dc.get_vm(vm_id)
            self.assertEqual(vm.mips, expected_mips)

    def test_datacenter_reset(self):
        dc = Datacenter()
        vm = dc.get_vm("VM1")
        t = Task(task_id="t1", task_length=400)
        vm.assign_task(t)
        self.assertEqual(vm.task_count, 1)

        dc.reset()
        self.assertEqual(vm.task_count, 0)
        self.assertEqual(vm.available_time, 0.0)


if __name__ == "__main__":
    unittest.main()
