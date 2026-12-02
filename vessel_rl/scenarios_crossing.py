"""Scenario distributions for the crossing-vessel experiment (CLAUDE.md,
"Nytt eksperiment"). No current. One kinematic target ship crosses the path
ahead of own ship from port or starboard, with a hidden intention.

Geometry: a crossing point is chosen at arc length `cross_s` on the path. Own
ship, following the path at ~5.15 m/s, reaches it at t_x = cross_s / 5.15 s.
The target's course is the path tangent at the crossing point rotated by
`side * cross_angle` (side = +1: target moves towards starboard, i.e. it comes
FROM PORT). It starts `speed * (t_x + dt_offset)` metres before the crossing
point along its own course, so that without manoeuvres and with dt_offset = 0
both ships arrive at the crossing point simultaneously.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from vessel_rl.target import Intention

OWN_SPEED = 5.15  # steady speed at Fx = 50 kN [m/s]


@dataclass
class CrossingScenario:
    path_seed: int
    psi0: float
    psi_offset: float
    has_target: bool
    side: int  # +1 from port, -1 from starboard
    cross_s: float  # [m]
    cross_angle: float  # [rad]
    speed: float  # [m/s]
    dt_offset: float  # [s]
    intention: Intention
    # kept for compatibility with GunnerusPathEnv.reset (no current)
    Uc: float = 0.0
    beta_rel: float = 0.0
    sigma: float = 0.0

    @property
    def t_cross(self) -> float:
        return self.cross_s / OWN_SPEED + self.dt_offset


@dataclass
class CrossingDist:
    name: str
    p_target: float = 0.8
    speed: tuple[float, float] = (2.0, 5.0)
    cross_angle_deg: tuple[float, float] = (45.0, 135.0)
    cross_s: tuple[float, float] = (300.0, 800.0)
    dt_offset: tuple[float, float] = (-15.0, 15.0)
    p_manoeuvre: float = 0.5
    p_course_given_manoeuvre: float = 0.7  # else speed change
    course_change_deg: tuple[float, float] = (30.0, 60.0)
    speed_factors: tuple[float, ...] = (0.5, 1.5)
    t_man_frac: tuple[float, float] = (0.3, 0.8)  # fraction of t_cross
    psi_offset_deg: tuple[float, float] = (-20.0, 20.0)
    sides: tuple[int, ...] = (-1, 1)  # +1 from port, -1 from starboard
    path_kwargs: dict = field(default_factory=dict)

    def sample_intention(self, rng: np.random.Generator, t_cross: float, t_now: float = 0.0) -> Intention:
        if rng.uniform() >= self.p_manoeuvre:
            return Intention("none")
        lo, hi = self.t_man_frac
        t_man = max(t_now, rng.uniform(lo, hi) * t_cross)
        if rng.uniform() < self.p_course_given_manoeuvre:
            d = np.deg2rad(rng.uniform(*self.course_change_deg)) * rng.choice([-1.0, 1.0])
            return Intention("course", t_man, delta_course=float(d))
        return Intention("speed", t_man, speed_factor=float(rng.choice(self.speed_factors)))

    def sample(self, rng: np.random.Generator) -> CrossingScenario:
        cross_s = float(rng.uniform(*self.cross_s))
        dt_offset = float(rng.uniform(*self.dt_offset))
        t_cross = cross_s / OWN_SPEED + dt_offset
        return CrossingScenario(
            path_seed=int(rng.integers(0, 2**31 - 1)),
            psi0=float(rng.uniform(-np.pi, np.pi)),
            psi_offset=float(np.deg2rad(rng.uniform(*self.psi_offset_deg))),
            has_target=bool(rng.uniform() < self.p_target),
            side=int(rng.choice(self.sides)),
            cross_s=cross_s,
            cross_angle=float(np.deg2rad(rng.uniform(*self.cross_angle_deg))),
            speed=float(rng.uniform(*self.speed)),
            dt_offset=dt_offset,
            intention=self.sample_intention(rng, t_cross),
        )


# ---- Training ---------------------------------------------------------------
TRAIN_X = CrossingDist("train")

# ---- Tests (expectations written down in CLAUDE.md before running) ----------
# 1. aleatoric along the episode: target always present, hidden intention as in training
TEST_ALE = CrossingDist("test_ale", p_target=1.0)
# reference: no target at all
TEST_NO_TARGET = CrossingDist("test_no_target", p_target=0.0)
# 3. epistemic (EQN analogue): target speed beyond the training range, intention fixed (no manoeuvre)
EPI_SPEEDS = {
    f"epi_speed{v:.0f}": CrossingDist(f"epi_speed{v:.0f}", p_target=1.0, speed=(v, v), p_manoeuvre=0.0)
    for v in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
}


# =============================================================================
# Setup v2 (simplified after rounds 1-4, decided with Filip 16 Nov 2026)
# -----------------------------------------------------------------------------
# * straight path (max_turn_deg = 0): every encounter looks the same from own ship,
# * target always from starboard, crossing angle 90 deg, crossing point at 550 m,
# * kept random: whether a target exists, its speed (2-5 m/s), the timing offset
#   (+-15 s, so some encounters are dangerous and some are not) and the hidden
#   intention (the only aleatoric source).
# =============================================================================
V2 = dict(path_kwargs=dict(max_turn_deg=0.0), sides=(-1,), cross_angle_deg=(90.0, 90.0), cross_s=(550.0, 550.0))
TRAIN_V2 = CrossingDist("train", **V2)
TEST_ALE_V2 = CrossingDist("test_ale", p_target=1.0, **V2)
TEST_NO_TARGET_V2 = CrossingDist("test_no_target", p_target=0.0, **V2)
EPI_SPEEDS_V2 = {
    f"epi_speed{v:.0f}": CrossingDist(f"epi_speed{v:.0f}", p_target=1.0, speed=(v, v), p_manoeuvre=0.0, **V2)
    for v in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
}
