"""Which version of the code produced a result (recorded with every experiment).

The revision is taken, in order, from:

1. Environment variables set by the launcher (``studio.sh --colab`` copies only
   ``backend/`` to the Colab VM, so the VM has no ``.git``):
   ``SIONNA_RT_STUDIO_GIT_COMMIT`` (full hash), ``SIONNA_RT_STUDIO_GIT_DIRTY``
   (``1`` when the working tree had uncommitted changes), and optionally
   ``SIONNA_RT_STUDIO_GIT_DESCRIBE`` (``git describe``) and
   ``SIONNA_RT_STUDIO_GIT_BRANCH``. ``GIT_COMMIT`` is accepted as a fallback.
2. ``git`` in the project checkout, for local runs (``./run.sh``).

If neither is available, the revision is unknown (``None``) rather than guessed.
"""
from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _git(*args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(_PROJECT_ROOT), *args],
            capture_output=True, text=True, timeout=5, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    value = out.stdout.strip()
    return value or None


def _from_environment() -> dict[str, Any] | None:
    commit = os.environ.get("SIONNA_RT_STUDIO_GIT_COMMIT") or os.environ.get("GIT_COMMIT")
    if not commit:
        return None
    dirty_raw = os.environ.get("SIONNA_RT_STUDIO_GIT_DIRTY")
    return {
        "commit": commit.strip(),
        "dirty": None if dirty_raw is None else dirty_raw.strip() == "1",
        "describe": os.environ.get("SIONNA_RT_STUDIO_GIT_DESCRIBE") or None,
        "branch": os.environ.get("SIONNA_RT_STUDIO_GIT_BRANCH") or None,
        "source": "launcher environment",
    }


def _from_git_checkout() -> dict[str, Any] | None:
    commit = _git("rev-parse", "HEAD")
    if not commit:
        return None
    status = _git("status", "--porcelain")
    return {
        "commit": commit,
        "dirty": bool(status),
        "describe": _git("describe", "--tags", "--always", "--dirty"),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "source": "git checkout",
    }


@lru_cache(maxsize=1)
def current_source_revision() -> dict[str, Any] | None:
    """Revision of the running backend, resolved once per process."""
    return _from_environment() or _from_git_checkout()
