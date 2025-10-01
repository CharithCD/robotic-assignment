"""Differential-drive robot model."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from . import config
from .math_utils import clamp, magnitude, wrap_angle


@dataclass
class RobotState:
    x: float
    y: float
    theta: float
    v: float = 0.0
    w: float = 0.0

    def as_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.theta)


@dataclass
class DifferentialDriveRobot:
    """Kinematic differential-drive robot model."""

    state: RobotState
    wheel_base: float = config.ROBOT_LENGTH
    wheel_radius: float = config.WHEEL_RADIUS
    history: List[Tuple[float, float]] = field(default_factory=list)

    def reset_history(self) -> None:
        self.history.clear()
        self.history.append((self.state.x, self.state.y))

    def append_history(self) -> None:
        self.history.append((self.state.x, self.state.y))
        if len(self.history) > config.TRAJECTORY_MAX_POINTS:
            self.history.pop(0)

    def update(
        self,
        v_command: float,
        w_command: float,
        dt: float,
        bounds: Optional[Tuple[float, float, float, float]] = None,
    ) -> None:
        """Integrate the robot state using commanded velocities."""
        v = clamp(v_command, -config.MAX_LINEAR_SPEED, config.MAX_LINEAR_SPEED)
        w = clamp(w_command, -config.MAX_ANGULAR_SPEED, config.MAX_ANGULAR_SPEED)

        self.state.v = v
        self.state.w = w

        self.state.x += v * math.cos(self.state.theta) * dt
        self.state.y += v * math.sin(self.state.theta) * dt
        self.state.theta = wrap_angle(self.state.theta + w * dt)

        if bounds is not None:
            left, top, right, bottom = bounds
            radius = config.ROBOT_RADIUS
            self.state.x = clamp(self.state.x, left + radius, right - radius)
            self.state.y = clamp(self.state.y, top + radius, bottom - radius)

        self.append_history()

    def wheel_speeds(self) -> Tuple[float, float]:
        """Return wheel angular velocities (rad/s)."""
        v = self.state.v
        w = self.state.w
        l = self.wheel_base
        r = self.wheel_radius
        left = (2 * v - w * l) / (2 * r)
        right = (2 * v + w * l) / (2 * r)
        return left, right

    def distance_and_heading_error(self, target: Tuple[float, float]) -> Tuple[float, float]:
        dx = target[0] - self.state.x
        dy = target[1] - self.state.y
        distance = magnitude(dx, dy)
        target_angle = math.atan2(dy, dx)
        heading_error = wrap_angle(target_angle - self.state.theta)
        return distance, heading_error

