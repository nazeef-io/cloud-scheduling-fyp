"""Graphical User Interface (GUI) for Cloud Task Scheduling Simulation.

Provides an interactive Tkinter interface for running FCFS, SJF, and EFT algorithms
on the GoCJ dataset across the IEEE Table 5 10-VM datacenter.
"""

import sys
import threading
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

from src.config import (
    DEFAULT_TASK_COUNTS,
    SUPPORTED_ALGORITHMS,
    TABLE_5_VM_SPECS,
    RESULTS_DIR,
    PLOTS_DIR,
    STYLE_CONFIG,
)
from src.dataset.loader import GoCJLoader, DatasetValidationError
from src.models.task import Task
from src.experiments.runner import ExperimentRunner
from src.metrics.evaluator import SimulationMetrics

logger = logging.getLogger("SimulationGUI")


class CloudSchedulerGUI:
    """Main Tkinter application for the cloud task scheduling simulation."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Task Scheduling in Cloud Computing — FYP Simulation System")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)

        self.runner = ExperimentRunner()
        self.current_metrics: List[SimulationMetrics] = []
        self.custom_tasks: Optional[List[Task]] = None
        self.custom_filepath: Optional[Path] = None

        self._build_ui()

    def _build_ui(self):
        # 1. Header Frame
        header_frame = tk.Frame(self.root, bg="#1E293B", pady=12, padx=16)
        header_frame.pack(fill=tk.X)

        title_lbl = tk.Label(
            header_frame,
            text="Cloud Task Scheduling Simulation System",
            font=("Helvetica", 16, "bold"),
            fg="#F8FAFC",
            bg="#1E293B",
        )
        title_lbl.pack(anchor=tk.W)

        subtitle_lbl = tk.Label(
            header_frame,
            text="GoCJ Google Cloud Workload | IEEE Access Table 5 Datacenter (10 VMs: 400 – 12,000 MIPS)",
            font=("Helvetica", 10),
            fg="#94A3B8",
            bg="#1E293B",
        )
        subtitle_lbl.pack(anchor=tk.W)

        # 2. Control Panel Frame
        control_frame = ttk.LabelFrame(self.root, text="Simulation Controls", padding=12)
        control_frame.pack(fill=tk.X, padx=16, pady=10)

        # Task Count selection
        ttk.Label(control_frame, text="Task Count:").grid(row=0, column=0, padx=6, pady=4, sticky=tk.W)
        self.task_count_var = tk.StringVar(value="100")
        self.task_combo = ttk.Combobox(
            control_frame,
            textvariable=self.task_count_var,
            values=[str(c) for c in DEFAULT_TASK_COUNTS],
            state="readonly",
            width=8,
        )
        self.task_combo.grid(row=0, column=1, padx=6, pady=4)

        # Algorithm selection
        ttk.Label(control_frame, text="Algorithm:").grid(row=0, column=2, padx=6, pady=4, sticky=tk.W)
        self.algo_var = tk.StringVar(value="All")
        self.algo_combo = ttk.Combobox(
            control_frame,
            textvariable=self.algo_var,
            values=["All"] + SUPPORTED_ALGORITHMS,
            state="readonly",
            width=10,
        )
        self.algo_combo.grid(row=0, column=3, padx=6, pady=4)

        # Dataset mode
        ttk.Label(control_frame, text="Dataset Mode:").grid(row=0, column=4, padx=6, pady=4, sticky=tk.W)
        self.mode_var = tk.StringVar(value="benchmark")
        self.mode_combo = ttk.Combobox(
            control_frame,
            textvariable=self.mode_var,
            values=["benchmark", "sequential", "random"],
            state="readonly",
            width=12,
        )
        self.mode_combo.grid(row=0, column=5, padx=6, pady=4)

        # Action Buttons
        self.run_btn = ttk.Button(
            control_frame,
            text="Run Simulation",
            command=self._on_run_clicked,
        )
        self.run_btn.grid(row=0, column=6, padx=10, pady=4)

        self.run_all_btn = ttk.Button(
            control_frame,
            text="Run All Benchmarks (100-1000)",
            command=self._on_run_full_suite_clicked,
        )
        self.run_all_btn.grid(row=0, column=7, padx=6, pady=4)

        self.export_btn = ttk.Button(
            control_frame,
            text="Export CSV",
            command=self._on_export_clicked,
        )
        self.export_btn.grid(row=0, column=8, padx=6, pady=4)

        # Row 1: Manual Dataset Upload and Information Banner
        self.upload_btn = ttk.Button(
            control_frame,
            text="Upload Custom Dataset...",
            command=self._on_upload_custom_dataset,
        )
        self.upload_btn.grid(row=1, column=0, columnspan=2, padx=6, pady=(8, 2), sticky=tk.W)

        self.dataset_info_lbl = tk.Label(
            control_frame,
            text="Active Source: Official GoCJ Benchmark Dataset (Default)",
            font=("Helvetica", 9),
            fg="#1E293B",
            anchor=tk.W,
        )
        self.dataset_info_lbl.grid(row=1, column=2, columnspan=5, padx=6, pady=(8, 2), sticky=tk.W)

        self.reset_dataset_btn = ttk.Button(
            control_frame,
            text="Reset to GoCJ",
            command=self._on_reset_to_gocj,
            state=tk.DISABLED,
        )
        self.reset_dataset_btn.grid(row=1, column=7, padx=6, pady=(8, 2), sticky=tk.W)

        # Status Label
        self.status_var = tk.StringVar(value="Ready. Select parameters and click 'Run Simulation'.")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=("Helvetica", 9),
            padx=8,
            pady=3,
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # 3. Main Content Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=6)

        # Tab 1: Table of Results
        self.tab_table = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_table, text="Results Table")
        self._build_table_tab()

        # Tab 2: Visual Charts
        self.tab_charts = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_charts, text="Comparison Charts")
        self._build_charts_tab()

        # Tab 3: VM Infrastructure
        self.tab_vms = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_vms, text="10-VM Datacenter State")
        self._build_vm_tab()

    def _build_table_tab(self):
        cols = (
            "algorithm",
            "task_count",
            "makespan",
            "utilization",
            "throughput",
            "turnaround",
            "waiting",
        )
        self.tree = ttk.Treeview(self.tab_table, columns=cols, show="headings", height=15)

        self.tree.heading("algorithm", text="Algorithm")
        self.tree.heading("task_count", text="Task Count")
        self.tree.heading("makespan", text="Makespan (s)")
        self.tree.heading("utilization", text="Resource Util. (%)")
        self.tree.heading("throughput", text="Throughput (tasks/s)")
        self.tree.heading("turnaround", text="Avg Turnaround (s)")
        self.tree.heading("waiting", text="Avg Waiting (s)")

        self.tree.column("algorithm", width=100, anchor=tk.CENTER)
        self.tree.column("task_count", width=90, anchor=tk.CENTER)
        self.tree.column("makespan", width=120, anchor=tk.E)
        self.tree.column("utilization", width=130, anchor=tk.E)
        self.tree.column("throughput", width=140, anchor=tk.E)
        self.tree.column("turnaround", width=130, anchor=tk.E)
        self.tree.column("waiting", width=120, anchor=tk.E)

        scrollbar = ttk.Scrollbar(self.tab_table, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)

    def _build_charts_tab(self):
        if not HAS_MATPLOTLIB:
            lbl = tk.Label(self.tab_charts, text="Matplotlib is required for embedded charts.", font=("Helvetica", 12))
            lbl.pack(pady=40)
            return

        self.chart_canvas_frame = tk.Frame(self.tab_charts)
        self.chart_canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.fig, self.axes = plt.subplots(1, 3, figsize=(14, 4.5), dpi=100)
        self.fig.tight_layout(pad=3.0)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.chart_canvas_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self._render_empty_chart()

    def _render_empty_chart(self):
        if not HAS_MATPLOTLIB:
            return
        for ax in self.axes:
            ax.clear()
            ax.text(0.5, 0.5, "No experiment data yet.\nClick 'Run Simulation' to visualize.",
                    ha="center", va="center", color="#64748B", fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
        self.canvas.draw()

    def _build_vm_tab(self):
        cols = ("vm_id", "mips", "tier", "assigned_tasks", "busy_time", "utilization")
        self.vm_tree = ttk.Treeview(self.tab_vms, columns=cols, show="headings", height=12)

        self.vm_tree.heading("vm_id", text="VM Identifier")
        self.vm_tree.heading("mips", text="Capacity (MIPS)")
        self.vm_tree.heading("tier", text="Processing Tier")
        self.vm_tree.heading("assigned_tasks", text="Assigned Tasks")
        self.vm_tree.heading("busy_time", text="Busy Time (s)")
        self.vm_tree.heading("utilization", text="Resource Utilization (%)")

        self.vm_tree.column("vm_id", width=120, anchor=tk.CENTER)
        self.vm_tree.column("mips", width=130, anchor=tk.CENTER)
        self.vm_tree.column("tier", width=150, anchor=tk.CENTER)
        self.vm_tree.column("assigned_tasks", width=130, anchor=tk.CENTER)
        self.vm_tree.column("busy_time", width=130, anchor=tk.E)
        self.vm_tree.column("utilization", width=160, anchor=tk.E)

        self.vm_tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        self._populate_initial_vms()

    def _populate_initial_vms(self):
        for item in self.vm_tree.get_children():
            self.vm_tree.delete(item)

        tier_map = {
            "VM1": "Low", "VM2": "Low", "VM3": "Low-Med", "VM4": "Medium",
            "VM5": "Medium", "VM6": "Med-High", "VM7": "High", "VM8": "High",
            "VM9": "Ultra-High", "VM10": "Ultra-High"
        }

        for vm_id, mips in TABLE_5_VM_SPECS.items():
            self.vm_tree.insert("", tk.END, values=(
                vm_id,
                f"{mips:,} MIPS",
                tier_map.get(vm_id, "Standard"),
                "0",
                "0.00 s",
                "0.00 %",
            ))

    def _on_upload_custom_dataset(self):
        """Handle manual dataset file upload (.txt or .csv)."""
        file_path = filedialog.askopenfilename(
            title="Select Custom Workload Dataset",
            filetypes=[
                ("Workload Files (*.txt, *.csv)", "*.txt *.csv"),
                ("Text Files (*.txt)", "*.txt"),
                ("CSV Files (*.csv)", "*.csv"),
                ("All Files (*.*)", "*.*"),
            ],
        )
        if not file_path:
            return

        try:
            path_obj = Path(file_path)
            tasks = GoCJLoader.load_custom_file(path_obj)
            stats = GoCJLoader.compute_statistics(tasks)

            self.custom_tasks = tasks
            self.custom_filepath = path_obj

            # Update UI
            info_text = (
                f"Custom: {path_obj.name} ({len(tasks)} tasks | "
                f"Min: {stats['min_mi']:,.0f} MI, Max: {stats['max_mi']:,.0f} MI, Mean: {stats['mean_mi']:,.0f} MI)"
            )
            self.dataset_info_lbl.config(text=info_text, fg="#047857")

            self.task_count_var.set(str(len(tasks)))
            self.task_combo.config(values=[str(len(tasks))])
            self.mode_var.set("custom")
            self.mode_combo.config(values=["custom", "benchmark", "sequential", "random"])

            self.run_all_btn.config(state=tk.DISABLED)
            self.reset_dataset_btn.config(state=tk.NORMAL)

            self.status_var.set(f"Loaded custom dataset '{path_obj.name}' with {len(tasks)} tasks.")
            messagebox.showinfo(
                "Dataset Uploaded Successfully",
                f"Loaded {len(tasks)} tasks from:\n{path_obj.name}\n\n"
                f"Workload Range: {stats['min_mi']:,.0f} – {stats['max_mi']:,.0f} MI\n"
                f"Average Workload: {stats['mean_mi']:,.0f} MI\n\n"
                f"Ready to run scheduling simulation!",
            )
        except Exception as e:
            logger.exception("Failed to load custom dataset")
            messagebox.showerror("Dataset Loading Error", f"Failed to load dataset file:\n{e}")

    def _on_reset_to_gocj(self):
        """Reset dataset source back to the official GoCJ benchmark suite."""
        self.custom_tasks = None
        self.custom_filepath = None

        self.dataset_info_lbl.config(
            text="Active Source: Official GoCJ Benchmark Dataset (Default)",
            fg="#1E293B",
        )
        self.task_combo.config(values=[str(c) for c in DEFAULT_TASK_COUNTS])
        self.task_count_var.set("100")
        self.mode_combo.config(values=["benchmark", "sequential", "random"])
        self.mode_var.set("benchmark")

        self.run_all_btn.config(state=tk.NORMAL)
        self.reset_dataset_btn.config(state=tk.DISABLED)

        self.status_var.set("Reset to official GoCJ benchmark dataset.")

    def _on_run_clicked(self):
        algo_choice = self.algo_var.get()
        algos = SUPPORTED_ALGORITHMS if algo_choice == "All" else [algo_choice]

        if self.custom_filepath is not None:
            self._start_simulation_thread([], algos, mode="custom", custom_file=self.custom_filepath)
            return

        try:
            task_count = int(self.task_count_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Please select a valid task count.")
            return

        mode = self.mode_var.get()
        self._start_simulation_thread([task_count], algos, mode=mode, custom_file=None)

    def _on_run_full_suite_clicked(self):
        algos = SUPPORTED_ALGORITHMS
        mode = self.mode_var.get()
        self._start_simulation_thread(DEFAULT_TASK_COUNTS, algos, mode=mode, custom_file=None)

    def _start_simulation_thread(
        self,
        task_counts: List[int],
        algos: List[str],
        mode: str,
        custom_file: Optional[Path] = None,
    ):
        self.run_btn.config(state=tk.DISABLED)
        self.run_all_btn.config(state=tk.DISABLED)
        if custom_file:
            self.status_var.set(f"Running simulation on custom file: {custom_file.name} ({len(algos)} algorithms)...")
        else:
            self.status_var.set(f"Running simulation: {len(task_counts)} workload sizes x {len(algos)} algorithms...")

        thread = threading.Thread(
            target=self._run_simulation_worker,
            args=(task_counts, algos, mode, custom_file),
            daemon=True,
        )
        thread.start()

    def _run_simulation_worker(
        self,
        task_counts: List[int],
        algos: List[str],
        mode: str,
        custom_file: Optional[Path] = None,
    ):
        try:
            runner = ExperimentRunner(
                task_counts=task_counts,
                algorithms=algos,
                mode=mode,
            )
            if custom_file is not None:
                runner.run_custom_file(custom_file, save_task_details=True)
            else:
                runner.run_all(save_task_details=True)
            self.root.after(0, self._on_simulation_complete, runner)
        except Exception as e:
            logger.exception("Simulation execution failed")
            self.root.after(0, self._on_simulation_error, str(e))

    def _on_simulation_complete(self, runner: ExperimentRunner):
        self.run_btn.config(state=tk.NORMAL)
        self.run_all_btn.config(state=tk.NORMAL)
        self.current_metrics.extend(runner.results)

        # Update Treeview
        for m in runner.results:
            self.tree.insert("", tk.END, values=(
                m.algorithm,
                m.task_count,
                f"{m.makespan_seconds:.2f}",
                f"{m.resource_utilization_percent:.2f}%",
                f"{m.throughput_tasks_per_sec:.4f}",
                f"{m.avg_turnaround_time_seconds:.2f}",
                f"{m.avg_waiting_time_seconds:.2f}",
            ))

        # Update Datacenter VM state from the last run
        if runner.results:
            last_run = runner.results[-1]
            last_dc = runner.datacenter
            makespan = last_run.makespan_seconds

            for item in self.vm_tree.get_children():
                self.vm_tree.delete(item)

            for vm in last_dc.vm_list:
                util = (vm.busy_time / makespan * 100.0) if makespan > 0 else 0.0
                self.vm_tree.insert("", tk.END, values=(
                    vm.vm_id,
                    f"{vm.mips:,} MIPS",
                    "Table 5",
                    vm.task_count,
                    f"{vm.busy_time:.2f} s",
                    f"{util:.2f} %",
                ))

        # Update Charts
        self._update_charts()
        self.status_var.set(f"Completed simulation of {len(runner.results)} experiment runs. Results saved.")
        messagebox.showinfo("Simulation Complete", f"Successfully executed {len(runner.results)} runs!")

    def _on_simulation_error(self, err_msg: str):
        self.run_btn.config(state=tk.NORMAL)
        self.run_all_btn.config(state=tk.NORMAL)
        self.status_var.set("Simulation failed.")
        messagebox.showerror("Error During Simulation", f"Simulation failed with error:\n{err_msg}")

    def _update_charts(self):
        if not HAS_MATPLOTLIB or not self.current_metrics:
            return

        for ax in self.axes:
            ax.clear()

        # Group metrics by algorithm
        data_by_algo: Dict[str, Dict[str, List]] = {
            "FCFS": {"tasks": [], "makespan": [], "util": [], "tp": []},
            "SJF": {"tasks": [], "makespan": [], "util": [], "tp": []},
            "EFT": {"tasks": [], "makespan": [], "util": [], "tp": []},
        }

        # Keep latest metric for each (algo, task_count)
        deduped = {}
        for m in self.current_metrics:
            deduped[(m.algorithm, m.task_count)] = m

        for (algo, count), m in sorted(deduped.items(), key=lambda x: x[0][1]):
            if algo in data_by_algo:
                data_by_algo[algo]["tasks"].append(m.task_count)
                data_by_algo[algo]["makespan"].append(m.makespan_seconds)
                data_by_algo[algo]["util"].append(m.resource_utilization_percent)
                data_by_algo[algo]["tp"].append(m.throughput_tasks_per_sec)

        # 1. Makespan Plot
        ax0 = self.axes[0]
        for algo, d in data_by_algo.items():
            if d["tasks"]:
                st = STYLE_CONFIG[algo]
                ax0.plot(d["tasks"], d["makespan"], label=algo, color=st["color"],
                         marker=st["marker"], linewidth=1.8, markersize=5)
        ax0.set_title("Makespan (s) [↓]", fontsize=10, fontweight="bold")
        ax0.set_xlabel("Tasks", fontsize=9)
        ax0.set_ylabel("Seconds", fontsize=9)
        ax0.grid(True, linestyle="--", alpha=0.5)
        ax0.legend(fontsize=8)

        # 2. Utilization Plot
        ax1 = self.axes[1]
        for algo, d in data_by_algo.items():
            if d["tasks"]:
                st = STYLE_CONFIG[algo]
                ax1.plot(d["tasks"], d["util"], label=algo, color=st["color"],
                         marker=st["marker"], linewidth=1.8, markersize=5)
        ax1.set_title("Resource Util. (%) [↑]", fontsize=10, fontweight="bold")
        ax1.set_xlabel("Tasks", fontsize=9)
        ax1.set_ylabel("Utilization (%)", fontsize=9)
        ax1.set_ylim(0, 105)
        ax1.grid(True, linestyle="--", alpha=0.5)
        ax1.legend(fontsize=8)

        # 3. Throughput Plot
        ax2 = self.axes[2]
        for algo, d in data_by_algo.items():
            if d["tasks"]:
                st = STYLE_CONFIG[algo]
                ax2.plot(d["tasks"], d["tp"], label=algo, color=st["color"],
                         marker=st["marker"], linewidth=1.8, markersize=5)
        ax2.set_title("Throughput (tasks/s) [↑]", fontsize=10, fontweight="bold")
        ax2.set_xlabel("Tasks", fontsize=9)
        ax2.set_ylabel("Tasks / s", fontsize=9)
        ax2.grid(True, linestyle="--", alpha=0.5)
        ax2.legend(fontsize=8)

        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

    def _on_export_clicked(self):
        if not self.current_metrics:
            messagebox.showwarning("No Data", "No experiment data to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="experiment_results.csv",
        )
        if file_path:
            import csv
            records = [m.to_dict() for m in self.current_metrics]
            fieldnames = list(records[0].keys())
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(records)
            messagebox.showinfo("Export Successful", f"Saved {len(records)} records to:\n{file_path}")


def launch_gui():
    """Application entry point."""
    try:
        root = tk.Tk()
    except tk.TclError as e:
        print(f"\n[ERROR] Unable to initialize GUI display: {e}")
        print("If you are running in a headless or SSH terminal without an active X11 display,")
        print("you can execute simulations and generate plots directly via CLI:")
        print("  python3 -m src.experiments.runner --tasks 100 200 500 1000 --plot\n")
        sys.exit(1)
    app = CloudSchedulerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
