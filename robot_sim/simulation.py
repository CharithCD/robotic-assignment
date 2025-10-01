"""Simulation core logic."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, Tuple

from . import config
from .controllers import ControllerManager
from .math_utils import clamp
from .robot import DifferentialDriveRobot, RobotState

_TARGET_PADDING = 24.0


@dataclass
class Telemetry:
    distance_error: float = 0.0
    heading_error: float = 0.0
    linear_command: float = 0.0
    angular_command: float = 0.0
    wheel_left: float = 0.0
    wheel_right: float = 0.0
    arrived: bool = False


@dataclass
class Simulation:
    controller_manager: ControllerManager = field(default_factory=ControllerManager)
    robot: DifferentialDriveRobot = field(
        default_factory=lambda: DifferentialDriveRobot(
            RobotState(
                x=config.ARENA_CENTER[0],
                y=config.ARENA_CENTER[1],
                theta=0.0,
            )
        )
    )
    target: Tuple[float, float] = field(
        default_factory=lambda: (
            config.ARENA_RECT[0] + config.ARENA_RECT[2] * 0.75,
            config.ARENA_RECT[1] + config.ARENA_RECT[3] * 0.35,
        )
    )
    telemetry: Telemetry = field(default_factory=Telemetry)
    stats: Dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.robot.reset_history()
        self.target = self._clamp_target(self.target)

    def _clamp_target(self, position: Tuple[float, float]) -> Tuple[float, float]:
        left, top, right, bottom = config.ARENA_BOUNDS
        x = clamp(position[0], left + _TARGET_PADDING, right - _TARGET_PADDING)
        y = clamp(position[1], top + _TARGET_PADDING, bottom - _TARGET_PADDING)
        return (x, y)

    def reset(self) -> None:
        self.robot.state = RobotState(
            x=config.ARENA_CENTER[0],
            y=config.ARENA_CENTER[1],
            theta=0.0,
        )
        self.robot.reset_history()
        self.controller_manager.reset()
        self.telemetry = Telemetry()
        self.target = self._clamp_target(self.target)

    def set_target(self, position: Tuple[float, float]) -> None:
        self.target = self._clamp_target(position)
        self.telemetry.arrived = False
        self.controller_manager.reset()

    def randomise_target(self) -> None:
        left, top, right, bottom = config.ARENA_BOUNDS
        self.set_target(
            (
                random.uniform(left + _TARGET_PADDING, right - _TARGET_PADDING),
                random.uniform(top + _TARGET_PADDING, bottom - _TARGET_PADDING),
            )
        )

    def distance_gains(self) -> Dict[str, float]:
        return self.controller_manager.distance_gains()

    def heading_gains(self) -> Dict[str, float]:
        return self.controller_manager.heading_gains()

    def adjust_distance_gain(self, term: str, delta: float) -> None:
        self.controller_manager.adjust_distance_gain(term, delta)

    def adjust_heading_gain(self, term: str, delta: float) -> None:
        self.controller_manager.adjust_heading_gain(term, delta)

    def update(self, dt: float) -> None:
        distance_error, heading_error = self.robot.distance_and_heading_error(self.target)

        linear_command = 0.0
        angular_command = 0.0

        if not self.telemetry.arrived:
            linear_command = self.controller_manager.compute_distance_control(distance_error, dt)
            angular_command = self.controller_manager.compute_heading_control(heading_error, dt)

            if distance_error < config.TARGET_THRESHOLD and abs(self.robot.state.v) < 10.0:
                self.telemetry.arrived = True
                linear_command = 0.0
                angular_command = 0.0

        self.robot.update(linear_command, angular_command, dt, config.ARENA_BOUNDS)
        wheel_left, wheel_right = self.robot.wheel_speeds()

        self.telemetry.distance_error = distance_error
        self.telemetry.heading_error = heading_error
        self.telemetry.linear_command = linear_command
        self.telemetry.angular_command = angular_command
        self.telemetry.wheel_left = wheel_left
        self.telemetry.wheel_right = wheel_right

        self.stats["distance_error"] = distance_error
        self.stats["heading_error"] = heading_error
        self.stats["linear_command"] = linear_command
        self.stats["angular_command"] = angular_command

    @property
    def distance_mode(self) -> str:
        return self.controller_manager.distance_mode

    def toggle_distance_mode(self) -> str:
        new_mode = self.controller_manager.toggle_distance_mode()
        self.telemetry.arrived = False
        return new_mode

