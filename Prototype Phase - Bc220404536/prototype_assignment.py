# Final Year Project - Prototype Phase
# Task Scheduling in Cloud Computing
# Task: Create 5 VMs, generate 100 random tasks, schedule randomly, and export to Excel

import random
import pandas as pd


# -------------------------------------------------------------
# Step 1: Virtual Machine and Task Setup
# -------------------------------------------------------------

class VirtualMachine:
    def __init__(self, vm_id, mips, ram=512):
        self.vm_id = vm_id
        self.mips = mips
        self.ram = ram  # 512 MB for all VMs as required
        self.assigned_tasks = []

    def assign_task(self, task):
        # Execution time (seconds) = Task size (MI) / VM MIPS
        exec_time = task.size / self.mips
        task.assigned_vm = self.vm_id
        task.execution_time = round(exec_time, 2)
        self.assigned_tasks.append(task)


class Task:
    def __init__(self, task_id, size):
        self.task_id = task_id
        self.size = size  # in Millions of Instructions (MI)
        self.assigned_vm = None
        self.execution_time = 0.0


def main():
    print("Task Scheduling in Cloud Computing - Prototype Phase")
    print("-----------------------------------------------------")

    # Step 1: Create datacenter with 5 VMs with given MIPS values
    vms = [
        VirtualMachine("VM1", 400),
        VirtualMachine("VM2", 440),
        VirtualMachine("VM3", 600),
        VirtualMachine("VM4", 800),
        VirtualMachine("VM5", 900)
    ]

    print("Step 1: Created 5 VMs with specified MIPS and 512 MB RAM.")

    # Step 2: Generate 100 random tasks with size between 15000 and 55000 MI
    # setting seed for reproducible results
    random.seed(42)
    tasks = []
    for i in range(1, 101):
        task_size = random.randint(15000, 55000)
        tasks.append(Task(f"Task_{i}", task_size))

    print(f"Step 2: Generated {len(tasks)} random tasks (15,000 - 55,000 MI).")

    # Step 3: Randomly allocate tasks to available VMs
    for task in tasks:
        chosen_vm = random.choice(vms)
        chosen_vm.assign_task(task)

    print("Step 3: Random task allocation to VMs completed.")

    # Step 4: Prepare data records for Excel export
    task_records = []
    for task in tasks:
        # find matching VM to extract its MIPS and RAM
        vm = next(v for v in vms if v.vm_id == task.assigned_vm)
        task_records.append({
            "Task ID": task.task_id,
            "Task Size (MI)": task.size,
            "Assigned VM": task.assigned_vm,
            "VM MIPS": vm.mips,
            "VM RAM (MB)": vm.ram,
            "Execution Time (s)": task.execution_time
        })

    df_tasks = pd.DataFrame(task_records)

    # Summary table for each VM
    vm_summary = []
    for vm in vms:
        total_time = sum(t.execution_time for t in vm.assigned_tasks)
        vm_summary.append({
            "VM ID": vm.vm_id,
            "MIPS": vm.mips,
            "RAM (MB)": vm.ram,
            "Tasks Assigned": len(vm.assigned_tasks),
            "Total Busy Time (s)": round(total_time, 2)
        })

    df_summary = pd.DataFrame(vm_summary)

    # Save to Excel file (.xlsx) with two sheets
    excel_filename = "task_vm_mapping.xlsx"
    with pd.ExcelWriter(excel_filename, engine="openpyxl") as writer:
        df_tasks.to_excel(writer, sheet_name="Task_Mapping", index=False)
        df_summary.to_excel(writer, sheet_name="VM_Summary", index=False)

    # Also save as CSV as backup
    df_tasks.to_csv("task_vm_mapping.csv", index=False)

    print(f"Step 4: Mapping successfully saved to '{excel_filename}'")
    print("-----------------------------------------------------")

    # Print summary output to console
    print("\nVM Allocation Summary:")
    print(df_summary.to_string(index=False))

    print("\nPreview of first 5 allocated tasks:")
    print(df_tasks.head().to_string(index=False))


if __name__ == "__main__":
    main()
