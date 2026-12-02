"""Kinematic target ship with a hidden intention.

The target is a point moving with constant course and speed in NED. Its
intention is sampled at reset and never observed by the agent:
  * "none":   keeps course and speed,
  * "course": changes course by `delta_course` (rate-limited) at time `t_man`,
  * "speed":  multiplies its speed by `speed_factor` at time `t_man`.
This is the aleatoric source of the crossing experiment (CLAUDE.md), modelled
on Hoel et al.'s EQN scenario with other vehicles of unknown intention.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from vessel_rl.path import wrap


@dataclass
class Intention:
    kind: str = "none"  # "none" | "course" | "speed"
    t_man: float = 0.0  # manoeuvre time [s] from episode start
    delta_course: float = 0.0  # [rad], signed
    speed_factor: float = 1.0


class TargetShip:
    TURN_RATE = np.deg2rad(3.0)  # [rad/s] maximum course change rate

    def __init__(self, pos: np.ndarray, course: float, speed: float, intention: Intention):
        self.pos = np.asarray(pos, dtype=float).copy()
        self.course = float(course)
        self.speed = float(speed)
        self.intention = intention
        self.course_target = self.course
        self.t = 0.0
        self.traj = [self.pos.copy()]
        self.manoeuvred = False

    @property
    def velocity(self) -> np.ndarray:
        return self.speed * np.array([np.cos(self.course), np.sin(self.course)])

    def step(self, dt: float) -> None:
        self.t += dt
        it = self.intention
        if not self.manoeuvred and it.kind != "none" and self.t >= it.t_man:
            self.manoeuvred = True
            if it.kind == "course":
                self.course_target = wrap(self.course + it.delta_course)
            elif it.kind == "speed":
                self.speed *= it.speed_factor
        err = wrap(self.course_target - self.course)
        self.course = wrap(self.course + np.clip(err, -self.TURN_RATE * dt, self.TURN_RATE * dt))
        self.pos = self.pos + dt * self.velocity
        self.traj.append(self.pos.copy())

    def resample_intention(self, intention: Intention) -> None:
        """Replace the (future) intention; used by the calibration test, where
        rollouts are restarted from a saved state with a fresh hidden intention."""
        assert intention.kind == "none" or intention.t_man >= self.t - 1e-6, "manoeuvre must lie in the future"
        self.intention = intention
        self.manoeuvred = False
