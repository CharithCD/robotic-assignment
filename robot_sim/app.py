"""Application entry point for the DDR simulation."""

from __future__ import annotations

import datetime
from pathlib import Path

import pygame

from . import config
from .simulation import Simulation
from .ui import SimulationUI

DISTANCE_GAIN_STEP = {"p": 0.1, "d": 0.05}
HEADING_GAIN_STEP = {"p": 0.2, "d": 0.05, "i": 0.005}


def _ensure_capture_dir() -> Path:
    path = Path("captures")
    path.mkdir(exist_ok=True)
    return path


def _save_screenshot(screen: pygame.Surface) -> None:
    capture_dir = _ensure_capture_dir()
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = capture_dir / f"simulation_{timestamp}.png"
    pygame.image.save(screen, file_path.as_posix())


def run() -> None:
    pygame.init()
    pygame.display.set_caption("Intelligent DDR Controller")
    screen = pygame.display.set_mode(config.WINDOW_SIZE)
    clock = pygame.time.Clock()

    simulation = Simulation()
    ui = SimulationUI(config.WINDOW_SIZE)

    running = True

    while running:
        dt_ms = clock.tick(config.FPS)
        dt = dt_ms / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    simulation.reset()
                elif event.key == pygame.K_TAB:
                    simulation.toggle_distance_mode()
                elif event.key == pygame.K_r:
                    simulation.randomise_target()
                elif event.key == pygame.K_s:
                    _save_screenshot(screen)
                elif event.key == pygame.K_1:
                    simulation.adjust_distance_gain("p", DISTANCE_GAIN_STEP["p"])
                elif event.key == pygame.K_2:
                    simulation.adjust_distance_gain("p", -DISTANCE_GAIN_STEP["p"])
                elif event.key == pygame.K_3:
                    simulation.adjust_distance_gain("d", DISTANCE_GAIN_STEP["d"])
                elif event.key == pygame.K_4:
                    simulation.adjust_distance_gain("d", -DISTANCE_GAIN_STEP["d"])
                elif event.key == pygame.K_5:
                    simulation.adjust_heading_gain("p", HEADING_GAIN_STEP["p"])
                elif event.key == pygame.K_6:
                    simulation.adjust_heading_gain("p", -HEADING_GAIN_STEP["p"])
                elif event.key == pygame.K_7:
                    simulation.adjust_heading_gain("d", HEADING_GAIN_STEP["d"])
                elif event.key == pygame.K_8:
                    simulation.adjust_heading_gain("d", -HEADING_GAIN_STEP["d"])
                elif event.key == pygame.K_9:
                    simulation.adjust_heading_gain("i", HEADING_GAIN_STEP["i"])
                elif event.key == pygame.K_0:
                    simulation.adjust_heading_gain("i", -HEADING_GAIN_STEP["i"])
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                simulation.set_target(event.pos)

        simulation.update(dt if dt > 0 else config.TIME_STEP)
        ui.draw(screen, simulation)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    run()
