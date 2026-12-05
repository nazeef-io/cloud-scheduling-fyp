"""Visualization Module for Cloud Task Scheduling Experiments.

Generates academic publication-quality figures comparing FCFS, SJF, and EFT.
Outputs high-DPI PNG and vector PDF charts.
"""

import logging
from pathlib import Path
from typing import Union, Optional, Any

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

from src.config import PLOTS_DIR, RESULTS_DIR, STYLE_CONFIG

logger = logging.getLogger(__name__)


def _load_dataframe(data: Union[Any, Path, str]) -> Any:
    """Normalize input into a pandas DataFrame."""
    if pd is None:
        raise ImportError(
            "pandas is required for generating visualization plots. "
            "Please run with the virtual environment activated: source .venv/bin/activate"
        )
    if isinstance(data, pd.DataFrame):
        return data.copy()
    path = Path(data)
    if not path.exists():
        raise FileNotFoundError(f"Results file not found: {path}")
    return pd.read_csv(path)


def plot_makespan(data: Union[pd.DataFrame, Path, str], save_path: Optional[Path] = None) -> Path:
    """Generate Task Count vs Makespan comparison plot."""
    df = _load_dataframe(data)
    out_path = save_path if save_path is not None else PLOTS_DIR / "makespan_comparison.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 5.5), dpi=300)
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            plt.plot(
                subset["task_count"],
                subset["makespan"],
                label=style["label"],
                color=style["color"],
                marker=style["marker"],
                linestyle=style["linestyle"],
                linewidth=2.2,
                markersize=8,
            )

    plt.title("Task Count vs. Makespan (Cloud Datacenter: 10 VMs)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Number of Tasks (Workload Scale)", fontsize=11, labelpad=8)
    plt.ylabel("Makespan (seconds) [Lower is Better]", fontsize=11, labelpad=8)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True, facecolor="white", framealpha=0.9, fontsize=10)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()

    logger.info(f"Saved Makespan plot to: {out_path}")
    return out_path


def plot_resource_utilization(data: Union[pd.DataFrame, Path, str], save_path: Optional[Path] = None) -> Path:
    """Generate Task Count vs Average Resource Utilization comparison plot."""
    df = _load_dataframe(data)
    out_path = save_path if save_path is not None else PLOTS_DIR / "resource_utilization_comparison.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 5.5), dpi=300)
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            plt.plot(
                subset["task_count"],
                subset["resource_utilization"],
                label=style["label"],
                color=style["color"],
                marker=style["marker"],
                linestyle=style["linestyle"],
                linewidth=2.2,
                markersize=8,
            )

    plt.title("Task Count vs. Average Resource Utilization", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Number of Tasks (Workload Scale)", fontsize=11, labelpad=8)
    plt.ylabel("Resource Utilization (%) [Higher is Better]", fontsize=11, labelpad=8)
    plt.ylim(0, 105)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True, facecolor="white", framealpha=0.9, fontsize=10)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()

    logger.info(f"Saved Resource Utilization plot to: {out_path}")
    return out_path


def plot_throughput(data: Union[pd.DataFrame, Path, str], save_path: Optional[Path] = None) -> Path:
    """Generate Task Count vs System Throughput comparison plot."""
    df = _load_dataframe(data)
    out_path = save_path if save_path is not None else PLOTS_DIR / "throughput_comparison.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 5.5), dpi=300)
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            plt.plot(
                subset["task_count"],
                subset["throughput"],
                label=style["label"],
                color=style["color"],
                marker=style["marker"],
                linestyle=style["linestyle"],
                linewidth=2.2,
                markersize=8,
            )

    plt.title("Task Count vs. System Throughput", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Number of Tasks (Workload Scale)", fontsize=11, labelpad=8)
    plt.ylabel("Throughput (tasks / second) [Higher is Better]", fontsize=11, labelpad=8)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(frameon=True, facecolor="white", framealpha=0.9, fontsize=10)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()

    logger.info(f"Saved Throughput plot to: {out_path}")
    return out_path


def plot_dashboard(data: Union[pd.DataFrame, Path, str], save_path: Optional[Path] = None) -> Path:
    """Generate 3-in-1 Academic Comparison Dashboard."""
    df = _load_dataframe(data)
    out_path = save_path if save_path is not None else PLOTS_DIR / "scheduling_metrics_dashboard.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(18, 5), dpi=300)

    # 1. Makespan
    ax = axes[0]
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            ax.plot(subset["task_count"], subset["makespan"], label=algo,
                    color=style["color"], marker=style["marker"], linewidth=2, markersize=7)
    ax.set_title("Makespan (seconds) [↓]", fontsize=12, fontweight="bold")
    ax.set_xlabel("Number of Tasks", fontsize=10)
    ax.set_ylabel("Seconds", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()

    # 2. Resource Utilization
    ax = axes[1]
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            ax.plot(subset["task_count"], subset["resource_utilization"], label=algo,
                    color=style["color"], marker=style["marker"], linewidth=2, markersize=7)
    ax.set_title("Resource Utilization (%) [↑]", fontsize=12, fontweight="bold")
    ax.set_xlabel("Number of Tasks", fontsize=10)
    ax.set_ylabel("Utilization (%)", fontsize=10)
    ax.set_ylim(0, 105)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()

    # 3. Throughput
    ax = axes[2]
    for algo, style in STYLE_CONFIG.items():
        subset = df[df["algorithm"] == algo].sort_values("task_count")
        if not subset.empty:
            ax.plot(subset["task_count"], subset["throughput"], label=algo,
                    color=style["color"], marker=style["marker"], linewidth=2, markersize=7)
    ax.set_title("Throughput (tasks/s) [↑]", fontsize=12, fontweight="bold")
    ax.set_xlabel("Number of Tasks", fontsize=10)
    ax.set_ylabel("Tasks / Second", fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()

    fig.suptitle("Comparative Evaluation of Cloud Task Scheduling Algorithms (GoCJ Workload, 10 Heterogeneous VMs)",
                 fontsize=14, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()

    logger.info(f"Saved 3-panel Dashboard to: {out_path}")
    return out_path


def generate_all_plots(data: Union[pd.DataFrame, Path, str] = None, output_dir: Optional[Path] = None) -> Dict[str, Path]:
    """Generate all four publication plots."""
    if data is None:
        data = RESULTS_DIR / "experiment_results.csv"

    out_dir = output_dir if output_dir is not None else PLOTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    paths = {
        "makespan": plot_makespan(data, out_dir / "makespan_comparison.png"),
        "utilization": plot_resource_utilization(data, out_dir / "resource_utilization_comparison.png"),
        "throughput": plot_throughput(data, out_dir / "throughput_comparison.png"),
        "dashboard": plot_dashboard(data, out_dir / "scheduling_metrics_dashboard.png"),
    }
    return paths
