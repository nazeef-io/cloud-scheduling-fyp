"""Task Scheduling in Cloud Computing FYP Package."""

import sys
from pathlib import Path

# Automatically inject local .venv packages if running with system Python
_root_dir = Path(__file__).resolve().parent.parent
_venv_packages = list(_root_dir.glob(".venv/lib/python*/site-packages"))
for _p in _venv_packages:
    _resolved = str(_p.resolve())
    if _resolved not in sys.path:
        sys.path.insert(0, _resolved)

__version__ = "1.0.0"

