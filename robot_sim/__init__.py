"""Package for the intelligent differential-drive robot simulation."""

from __future__ import annotations

__all__ = ["run"]


def run() -> None:
    from .app import run as _run

    _run()

