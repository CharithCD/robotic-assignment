"""Centralised configuration for the DDR simulation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple


WINDOW_SIZE: Tuple[int, int] = (1100, 780)
ARENA_MARGIN = 60
FPS = 60
TIME_STEP = 1.0 / FPS

ROBOT_RADIUS = 22
ROBOT_LENGTH = 58  # Approximate axle length (distance between wheels)
WHEEL_RADIUS = 18
MAX_LINEAR_SPEED = 180.0  # pixels per second
MAX_ANGULAR_SPEED = 2.5  # radians per second

TARGET_THRESHOLD = 15.0

TRAJECTORY_MAX_POINTS = 2000

GRID_SPACING = 60


@dataclass(frozen=True)
class UiPalette:
    background: Tuple[int, int, int]
    grid_primary: Tuple[int, int, int]
    grid_secondary: Tuple[int, int, int]
    hud_panel: Tuple[int, int, int]
    hud_text: Tuple[int, int, int]
    highlight: Tuple[int, int, int]
    target: Tuple[int, int, int]
    robot_body: Tuple[int, int, int]
    robot_heading: Tuple[int, int, int]
    trail: Tuple[int, int, int]
    trail_fade: Tuple[int, int, int]


PALETTE = UiPalette(
    background=(18, 24, 38),
    grid_primary=(42, 51, 68),
    grid_secondary=(28, 34, 48),
    hud_panel=(28, 35, 52),
    hud_text=(220, 232, 245),
    highlight=(255, 170, 40),
    target=(88, 190, 120),
    robot_body=(90, 140, 255),
    robot_heading=(255, 112, 112),
    trail=(120, 150, 255),
    trail_fade=(60, 80, 140),
)


DEFAULT_LINEAR_GAINS = {
    "p": 1.2,
    "d": 0.4,
}

DEFAULT_ANGULAR_GAINS = {
    "p": 3.4,
    "i": 0.02,
    "d": 0.65,
}

HUD_FONT_FALLBACK = "consolas"

HUD_PANEL_WIDTH = 340
HUD_PANEL_HEIGHT = 420
HUD_PANEL_MARGIN = 24
HUD_PANEL_GAP = 16

ARENA_RECT = (
    ARENA_MARGIN,
    ARENA_MARGIN,
    WINDOW_SIZE[0] - HUD_PANEL_WIDTH - HUD_PANEL_MARGIN - HUD_PANEL_GAP - ARENA_MARGIN,
    WINDOW_SIZE[1] - 2 * ARENA_MARGIN,
)
ARENA_BOUNDS = (
    ARENA_RECT[0],
    ARENA_RECT[1],
    ARENA_RECT[0] + ARENA_RECT[2],
    ARENA_RECT[1] + ARENA_RECT[3],
)
ARENA_CENTER = (
    ARENA_RECT[0] + ARENA_RECT[2] / 2,
    ARENA_RECT[1] + ARENA_RECT[3] / 2,
)
