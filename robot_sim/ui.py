"""UI layer for rendering the simulation."""

from __future__ import annotations

import math
from typing import Sequence, Tuple

import pygame
import pygame.freetype

from . import config
from .simulation import Simulation

VectorLike = Tuple[float, float]


class SimulationUI:
    """Handles all drawing and lightweight user interface concerns."""

    def __init__(self, window_size: Tuple[int, int]) -> None:
        self.window_size = window_size
        pygame.freetype.init()
        self.font = pygame.freetype.SysFont(config.HUD_FONT_FALLBACK, 18)
        self.small_font = pygame.freetype.SysFont(config.HUD_FONT_FALLBACK, 14)
        self.title_font = pygame.freetype.SysFont(config.HUD_FONT_FALLBACK, 30)
        self.background = self._build_background()
        self.arena_rect = pygame.Rect(
            int(config.ARENA_RECT[0]),
            int(config.ARENA_RECT[1]),
            int(config.ARENA_RECT[2]),
            int(config.ARENA_RECT[3]),
        )
        panel_left = int(config.ARENA_BOUNDS[2] + config.HUD_PANEL_GAP)
        self.panel_rect = pygame.Rect(
            panel_left,
            config.HUD_PANEL_MARGIN,
            config.HUD_PANEL_WIDTH,
            config.HUD_PANEL_HEIGHT,
        )

    def _build_background(self) -> pygame.Surface:
        width, height = self.window_size
        surface = pygame.Surface((width, height))
        gradient = pygame.Surface((width, height))
        for y in range(height):
            blend = y / max(1, height - 1)
            r = int(config.PALETTE.background[0] * (1 - blend) + 8 * blend)
            g = int(config.PALETTE.background[1] * (1 - blend) + 12 * blend)
            b = int(config.PALETTE.background[2] * (1 - blend) + 24 * blend)
            pygame.draw.line(gradient, (r, g, b), (0, y), (width, y))
        surface.blit(gradient, (0, 0))

        grid_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        spacing = config.GRID_SPACING
        for x in range(0, width, spacing):
            color = config.PALETTE.grid_secondary if (x // spacing) % 2 else config.PALETTE.grid_primary
            pygame.draw.line(grid_surface, color + (50,), (x, 0), (x, height), 1)
        for y in range(0, height, spacing):
            color = config.PALETTE.grid_secondary if (y // spacing) % 2 else config.PALETTE.grid_primary
            pygame.draw.line(grid_surface, color + (50,), (0, y), (width, y), 1)

        surface.blit(grid_surface, (0, 0))
        return surface.convert()

    def draw(self, screen: pygame.Surface, sim: Simulation) -> None:
        screen.blit(self.background, (0, 0))
        self._draw_arena_bounds(screen)
        self._draw_target(screen, sim.target)
        self._draw_trajectory(screen, sim.robot.history)
        self._draw_robot(screen, sim.robot)
        self._draw_hud(screen, sim)

    def _draw_arena_bounds(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, config.PALETTE.grid_primary, self.arena_rect, width=2, border_radius=12)
        # Subtle divider between arena and HUD panel.
        divider_x = self.panel_rect.left - config.HUD_PANEL_GAP // 2
        pygame.draw.line(
            screen,
            config.PALETTE.grid_primary,
            (divider_x, config.HUD_PANEL_MARGIN),
            (divider_x, self.panel_rect.bottom + 12),
            1,
        )

    def _draw_target(self, screen: pygame.Surface, target: VectorLike) -> None:
        center = (int(target[0]), int(target[1]))
        pygame.draw.circle(screen, config.PALETTE.target, center, 12, width=2)
        pygame.draw.circle(screen, config.PALETTE.target, center, 4)

    def _draw_trajectory(self, screen: pygame.Surface, points: Sequence[VectorLike]) -> None:
        if len(points) < 2:
            return

        trail_surface = pygame.Surface(self.window_size, pygame.SRCALPHA)
        max_len = min(len(points), 240)
        recent = points[-max_len:]
        for idx in range(len(recent) - 1):
            alpha = int(255 * (idx / (len(recent) - 1))) if len(recent) > 1 else 180
            color = (*config.PALETTE.trail, max(90, alpha))
            start = (int(recent[idx][0]), int(recent[idx][1]))
            end = (int(recent[idx + 1][0]), int(recent[idx + 1][1]))
            pygame.draw.line(trail_surface, color, start, end, 3)
        screen.blit(trail_surface, (0, 0))

    def _draw_robot(self, screen: pygame.Surface, robot) -> None:
        x, y = robot.state.x, robot.state.y
        theta = robot.state.theta
        radius = config.ROBOT_RADIUS

        body_surface = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(
            body_surface,
            config.PALETTE.robot_body + (220,),
            (radius * 2, radius * 2),
            radius,
        )
        pygame.draw.circle(
            body_surface,
            config.PALETTE.robot_body + (120,),
            (radius * 2, radius * 2),
            radius - 5,
        )
        heading_length = radius * 1.6
        end_pos = (
            radius * 2 + math.cos(theta) * heading_length,
            radius * 2 + math.sin(theta) * heading_length,
        )
        pygame.draw.line(
            body_surface,
            config.PALETTE.robot_heading + (255,),
            (radius * 2, radius * 2),
            end_pos,
            4,
        )
        wheel_offset = config.ROBOT_LENGTH / 2
        left_wheel = (
            radius * 2 + math.cos(theta + math.pi / 2) * wheel_offset,
            radius * 2 + math.sin(theta + math.pi / 2) * wheel_offset,
        )
        right_wheel = (
            radius * 2 + math.cos(theta - math.pi / 2) * wheel_offset,
            radius * 2 + math.sin(theta - math.pi / 2) * wheel_offset,
        )
        pygame.draw.circle(body_surface, (255, 255, 255, 25), (radius * 2, radius * 2), radius + 6, width=6)
        pygame.draw.circle(body_surface, config.PALETTE.robot_body + (160,), left_wheel, 5)
        pygame.draw.circle(body_surface, config.PALETTE.robot_body + (160,), right_wheel, 5)

        screen.blit(body_surface, (x - radius * 2, y - radius * 2))

    def _draw_hud(self, screen: pygame.Surface, sim: Simulation) -> None:
        pygame.draw.rect(screen, config.PALETTE.hud_panel, self.panel_rect, border_radius=12)
        pygame.draw.rect(screen, config.PALETTE.highlight, self.panel_rect, width=2, border_radius=12)

        title_rect = pygame.Rect(self.panel_rect.x + 16, self.panel_rect.y + 16, self.panel_rect.width - 32, 32)
        self.title_font.render_to(screen, title_rect.topleft, "DDR Controller", config.PALETTE.hud_text)

        distance_gains = sim.distance_gains()
        heading_gains = sim.heading_gains()

        lines = [
            f"Distance mode: {sim.distance_mode}",
            f"Distance error: {sim.telemetry.distance_error:6.2f} px",
            f"Heading error: {math.degrees(sim.telemetry.heading_error):6.2f} deg",
            f"Linear cmd: {sim.telemetry.linear_command:7.2f} px/s",
            f"Angular cmd: {math.degrees(sim.telemetry.angular_command):7.2f} deg/s",
            f"Wheel L: {sim.telemetry.wheel_left:6.2f} rad/s",
            f"Wheel R: {sim.telemetry.wheel_right:6.2f} rad/s",
            f"Arrived: {'Yes' if sim.telemetry.arrived else 'No'}",
            f"P gain (distance): {distance_gains['p']:.2f}",
            f"D gain (distance): {distance_gains['d']:.2f}",
            f"P gain (heading): {heading_gains['p']:.2f}",
            f"I gain (heading): {heading_gains['i']:.3f}",
            f"D gain (heading): {heading_gains['d']:.2f}",
        ]
        y = title_rect.bottom + 10
        for line in lines:
            self.font.render_to(screen, (self.panel_rect.x + 16, y), line, config.PALETTE.hud_text)
            y += 24

        instructions = [
            "Controls:",
            "[SPACE] Reset",
            "[TAB] Toggle P/PD",
            "[R] New target",
            "[Click] Set target",
            "[S] Save screenshot",
            "[1/2] +/- distance P",
            "[3/4] +/- distance D",
            "[5/6] +/- heading P",
            "[7/8] +/- heading D",
            "[9/0] +/- heading I",
            "[ESC] Quit",
        ]
        y += 12
        for line in instructions:
            color = config.PALETTE.highlight if line.endswith(":") else config.PALETTE.hud_text
            self.small_font.render_to(screen, (self.panel_rect.x + 16, y), line, color)
            y += 20

