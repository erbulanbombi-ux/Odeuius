"""Resolve Odeuius_HOME for standalone skill scripts.

Skill scripts may run outside the Odeuius process (system Python, nix env,
CI) where ``Odeuius_constants`` is not importable.  This module provides the
same ``get_Odeuius_home()`` contract without requiring it on ``sys.path``.

When ``Odeuius_constants`` IS available it is used directly so profile
resolution and any future enhancements are picked up automatically.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    from Odeuius_constants import get_Odeuius_home as get_Odeuius_home
except (ModuleNotFoundError, ImportError):

    def get_Odeuius_home() -> Path:
        """Return the Odeuius home directory (default: ``~/.Odeuius``)."""
        val = os.environ.get("Odeuius_HOME", "").strip()
        return Path(val) if val else Path.home() / ".Odeuius"
