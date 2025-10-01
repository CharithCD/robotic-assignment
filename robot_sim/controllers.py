"""PID-style controllers used in the DDR simulation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from . import config
from .math_utils import clamp


@dataclass
class ControllerState:
    previous_error: float = 0.0
    integral: float = 0.0


class PIDController:
    """A lightweight PID controller.

    Works for pure P/PD/PID depending on which gains are provided. Integral action is
    automatically clamped to avoid windup.
    """

    def __init__(
        self,
        kp: float,
        ki: float = 0.0,
        kd: float = 0.0,
        *,
        integral_limit: Optional[float] = None,
        output_limit: Optional[float] = None,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral_limit = integral_limit
        self.output_limit = output_limit
        self.state = ControllerState()

    def reset(self) -> None:
        self.state = ControllerState()

    def set_gain(self, term: str, value: float) -> None:
        value = max(0.0, value)
        if term == "p":
            self.kp = value
        elif term == "i":
            self.ki = value
        elif term == "d":
            self.kd = value
        else:
            raise ValueError(f"Unknown gain term: {term}")

    def adjust_gain(self, term: str, delta: float) -> None:
        self.set_gain(term, self.get_gain(term) + delta)

    def get_gain(self, term: str) -> float:
        if term == "p":
            return self.kp
        if term == "i":
            return self.ki
        if term == "d":
            return self.kd
        raise ValueError(f"Unknown gain term: {term}")

    def gains(self) -> dict[str, float]:
        return {"p": self.kp, "i": self.ki, "d": self.kd}

    def update(self, error: float, dt: float) -> float:
        derivative = 0.0
        if dt > 0:
            derivative = (error - self.state.previous_error) / dt

        self.state.integral += error * dt
        if self.integral_limit is not None:
            self.state.integral = clamp(
                self.state.integral, -self.integral_limit, self.integral_limit
            )

        output = (
            self.kp * error
            + self.ki * self.state.integral
            + self.kd * derivative
        )

        if self.output_limit is not None:
            output = clamp(output, -self.output_limit, self.output_limit)

        self.state.previous_error = error
        return output


class ControllerManager:
    """Stores and switches between the assignment's controller variants."""

    def __init__(self) -> None:
        self.distance_mode = "P"
        self.distance_controllers = {
            "P": PIDController(kp=config.DEFAULT_LINEAR_GAINS["p"], output_limit=config.MAX_LINEAR_SPEED),
            "PD": PIDController(
                kp=config.DEFAULT_LINEAR_GAINS["p"],
                kd=config.DEFAULT_LINEAR_GAINS["d"],
                output_limit=config.MAX_LINEAR_SPEED,
            ),
        }
        self.heading_controller = PIDController(
            kp=config.DEFAULT_ANGULAR_GAINS["p"],
            ki=config.DEFAULT_ANGULAR_GAINS["i"],
            kd=config.DEFAULT_ANGULAR_GAINS["d"],
            integral_limit=2.5,
            output_limit=config.MAX_ANGULAR_SPEED,
        )

    def set_distance_mode(self, mode: str) -> None:
        if mode not in self.distance_controllers:
            raise ValueError(f"Unknown controller mode: {mode}")
        self.distance_mode = mode
        self.distance_controllers[mode].reset()

    def toggle_distance_mode(self) -> str:
        modes = list(self.distance_controllers)
        next_index = (modes.index(self.distance_mode) + 1) % len(modes)
        new_mode = modes[next_index]
        self.set_distance_mode(new_mode)
        return new_mode

    def reset(self) -> None:
        for controller in self.distance_controllers.values():
            controller.reset()
        self.heading_controller.reset()

    def compute_distance_control(self, error: float, dt: float) -> float:
        controller = self.distance_controllers[self.distance_mode]
        return controller.update(error, dt)

    def compute_heading_control(self, error: float, dt: float) -> float:
        return self.heading_controller.update(error, dt)

    def distance_gains(self) -> dict[str, float]:
        # Report the gains of the PD controller as the reference values.
        return self.distance_controllers["PD"].gains()

    def heading_gains(self) -> dict[str, float]:
        return self.heading_controller.gains()

    def adjust_distance_gain(self, term: str, delta: float) -> None:
        if term == "p":
            for controller in self.distance_controllers.values():
                controller.adjust_gain("p", delta)
        elif term == "d":
            pd_controller = self.distance_controllers["PD"]
            pd_controller.adjust_gain("d", delta)
            # Ensure the pure P controller remains derivative-free.
            self.distance_controllers["P"].set_gain("d", 0.0)
        elif term == "i":
            for controller in self.distance_controllers.values():
                controller.adjust_gain("i", delta)
        else:
            raise ValueError(f"Unknown distance gain: {term}")

    def adjust_heading_gain(self, term: str, delta: float) -> None:
        self.heading_controller.adjust_gain(term, delta)

