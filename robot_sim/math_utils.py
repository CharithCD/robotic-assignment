"""Math helpers for the simulation."""

from __future__ import annotations

import math


def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp ``value`` between bounds."""
    return max(min_value, min(value, max_value))


def wrap_angle(angle: float) -> float:
    """Wrap an angle to the ``[-pi, pi]`` range."""
    wrapped = (angle + math.pi) % (2 * math.pi) - math.pi
    return wrapped


def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between ``a`` and ``b`` with factor ``t``."""
    return a + (b - a) * t


def magnitude(x: float, y: float) -> float:
    """Euclidean magnitude of a 2D vector."""
    return math.hypot(x, y)
