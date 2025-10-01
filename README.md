# Intelligent Differential-Drive Robot Simulation

This project accompanies **IE4060 - Robotics and Intelligent Systems Assignment 01**. It implements a simulated differential-drive robot with proportional (P), proportional-derivative (PD), and proportional-integral-derivative (PID) controllers, rendered with a polished Pygame interface.

## Features
- Continuous-time DDR kinematics with configurable wheel base and radius.
- Distance control using switchable P and PD strategies.
- Heading control using a tuned PID controller with windup protection.
- Smooth visualisation of the robot, heading vector, target, and fading trajectory.
- Heads-up display with real-time telemetry and quick keyboard shortcuts.
- Screenshot capture utility for the accompanying report.

## Getting Started

### 1. Install dependencies
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

### 2. Run the simulator
```bash
python main.py
```

## Controls
- Left click - set a new target position.
- R - randomise the target.
- TAB - toggle between P and PD distance controllers.
- SPACE - reset the robot to the arena centre.
- S - save a screenshot into the captures/ directory.
- ESC - quit the simulation.

## Report Pointers
- Use the equations in `robot_sim/robot.py` and `robot_sim/controllers.py` for the derivations section.
- Capture qualitative differences between P and PD control (overshoot vs smooth stopping).
- Document tuning notes for the PID heading controller and include saved screenshots.

## Directory Overview
```
+-- Assignment 01.pdf (brief)
+-- Assignment 01.txt (extracted brief)
+-- README.md
+-- requirements.txt
+-- main.py
+-- robot_sim
    +-- __init__.py
    +-- app.py
    +-- config.py
    +-- controllers.py
    +-- math_utils.py
    +-- robot.py
    +-- simulation.py
    +-- ui.py
```

## Next Steps
- Run the simulator, fine-tune gain values, and log observations.
- Export key frames for inclusion in the written report.
- Expand the codebase with additional experiments (for example, obstacle avoidance) if desired.
