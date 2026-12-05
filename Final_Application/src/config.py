"""Centralized Simulation Configuration.

Defines all constants, paths, VM specifications from IEEE Table 5,
dataset parameters, and simulation assumptions.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any

# ---------------------------------------------------------
# Filesystem Paths & Virtual Environment Auto-Discovery
# ---------------------------------------------------------
SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"
RESULTS_DIR = EXPERIMENTS_DIR / "results"
PLOTS_DIR = EXPERIMENTS_DIR / "plots"

# Automatically register local project .venv packages into sys.path
def _ensure_venv_packages() -> None:
    venv_site_packages = list(PROJECT_ROOT.glob(".venv/lib/python*/site-packages"))
    for p in venv_site_packages:
        resolved = str(p.resolve())
        if resolved not in sys.path:
            sys.path.insert(0, resolved)

_ensure_venv_packages()

# Ensure directories exist
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# Academic Styling Configuration for Algorithms
# ---------------------------------------------------------
STYLE_CONFIG: Dict[str, Dict[str, Any]] = {
    "FCFS": {"color": "#D95F02", "marker": "o", "linestyle": "-", "label": "FCFS (First Come First Served)"},
    "SJF":  {"color": "#7570B3", "marker": "s", "linestyle": "--", "label": "SJF (Shortest Job First)"},
    "EFT":  {"color": "#1B9E77", "marker": "^", "linestyle": "-.", "label": "EFT (Earliest Finish Time)"},
}

# ---------------------------------------------------------
# Datacenter & VM Specifications (Extracted from Table 5)
# Paper: Khan et al., IEEE Access 2024, DOI: 10.1109/ACCESS.2024.3364700
# ---------------------------------------------------------
DATACENTER_COUNT: int = 1
HOSTS_COUNT: int = 3
RAM_RANGE_MB: tuple = (512, 14436)

# Exact 10-VM heterogeneous processing capacities in MIPS
TABLE_5_VM_SPECS: Dict[str, int] = {
    "VM1": 400,
    "VM2": 440,
    "VM3": 600,
    "VM4": 800,
    "VM5": 900,
    "VM6": 1200,
    "VM7": 2000,
    "VM8": 4000,
    "VM9": 10000,
    "VM10": 12000,
}

TOTAL_DATACENTER_MIPS: int = sum(TABLE_5_VM_SPECS.values())  # 32,340 MIPS

# ---------------------------------------------------------
# Experiment Workload Parameters
# ---------------------------------------------------------
DEFAULT_TASK_COUNTS: List[int] = [
    100, 200, 300, 400, 500, 600, 700, 800, 900, 1000
]

SUPPORTED_ALGORITHMS: List[str] = ["FCFS", "SJF", "EFT"]

# ---------------------------------------------------------
# Simulation Assumptions & Units
# ---------------------------------------------------------
RANDOM_SEED: int = 42
DEFAULT_ARRIVAL_TIME: float = 0.0  # Batch arrival at t=0
PREEMPTION_ALLOWED: bool = False   # Non-preemptive execution
TASK_MIGRATION_ALLOWED: bool = False

TASK_LENGTH_UNIT: str = "MI"            # Million Instructions
VM_CAPACITY_UNIT: str = "MIPS"          # Million Instructions Per Second
TIME_UNIT: str = "seconds"              # Seconds (MI / MIPS = seconds)
THROUGHPUT_UNIT: str = "tasks/second"   # Tasks completed per second
UTILIZATION_UNIT: str = "%"             # Percentage
