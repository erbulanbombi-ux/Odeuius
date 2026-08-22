"""Resolve Odeuius_HOME for standalone skill scripts.

Skill scripts may run outside the Odeuius process (e.g. system Python,
nix env, CI) where ``Odeuius_constants`` is not importable.  This module
provides the same ``get_Odeuius_home()`` and ``display_Odeuius_home()``
contracts as ``Odeuius_constants`` without requiring it on ``sys.path``.

When ``Odeuius_constants`` IS available it is used directly so that any
future enhancements (profile resolution, Docker detection, etc.) are
picked up automatically.  The fallback path replicates the core logic
from ``Odeuius_constants.py`` using only the stdlib.

All scripts under ``google-workspace/scripts/`` should import from here
instead of duplicating the ``Odeuius_HOME = Path(os.getenv(...))`` pattern.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    from Odeuius_constants import display_Odeuius_home as display_Odeuius_home
    from Odeuius_constants import get_Odeuius_home as get_Odeuius_home
except (ModuleNotFoundError, ImportError):

    def get_Odeuius_home() -> Path:
        """Return the Odeuius home directory (default: ~/.Odeuius).

        Mirrors ``Odeuius_constants.get_Odeuius_home()``."""
        val = os.environ.get("Odeuius_HOME", "").strip()
        return Path(val) if val else Path.home() / ".Odeuius"

    def display_Odeuius_home() -> str:
        """Return a user-friendly ``~/``-shortened display string.

        Mirrors ``Odeuius_constants.display_Odeuius_home()``."""
        home = get_Odeuius_home()
        try:
            return "~/" + str(home.relative_to(Path.home()))
        except ValueError:
            return str(home)
