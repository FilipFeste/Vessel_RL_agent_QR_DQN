"""Scenario distributions with explicit training and test sets.

A scenario = (path, mean current speed, current direction relative to the
initial path heading, fluctuation intensity sigma, initial heading offset).

Current direction convention: `beta_rel` is the direction the current flows
TOWARDS, measured from the initial path tangent, positive clockwise (NED,
z down). beta_rel in (0, pi) means the water moves towards starboard, i.e. the
current comes FROM PORT. The training sector is from port; the held-out
(epistemic) sector is from starboard, which the agent never sees in training.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Scenario:
    path_seed: int
    psi0: float
    Uc: float
    beta_rel: float
    sigma: float
    psi_offset: float  # initial heading offset from path tangent [rad]

    @property
    def side(self) -> str:
        return "port" if 0 < ((self.beta_rel + np.pi) % (2 * np.pi) - np.pi) < np.pi else "starboard"


@dataclass
class ScenarioDist:
    """Uniform ranges for every scenario variable."""

    name: str
    beta_rel_deg: tuple[float, float] = (20.0, 160.0)  # from port
    Uc: tuple[float, float] = (0.1, 0.5)
    sigma: tuple[float, float] = (0.0, 0.2)
    psi_offset_deg: tuple[float, float] = (-20.0, 20.0)
    path_kwargs: dict = field(default_factory=dict)

    def sample(self, rng: np.random.Generator) -> Scenario:
        return Scenario(
            path_seed=int(rng.integers(0, 2**31 - 1)),
            psi0=float(rng.uniform(-np.pi, np.pi)),
            Uc=float(rng.uniform(*self.Uc)),
            beta_rel=float(np.deg2rad(rng.uniform(*self.beta_rel_deg))),
            sigma=float(rng.uniform(*self.sigma)),
            psi_offset=float(np.deg2rad(rng.uniform(*self.psi_offset_deg))),
        )


# ---- Training distribution ------------------------------------------------
TRAIN = ScenarioDist(name="train", beta_rel_deg=(20.0, 160.0), sigma=(0.0, 0.2))

# ---- 2x2 test matrix: {in-dist, held-out direction} x {low, high sigma} ----
# sigma values are fixed (not sampled) in the test cells so the aleatoric lever
# is clean; the high value sits at the top of the training range.
TEST_MATRIX = {
    "port_sigma0.00": ScenarioDist("port_sigma0.00", beta_rel_deg=(20.0, 160.0), sigma=(0.0, 0.0)),
    "port_sigma0.20": ScenarioDist("port_sigma0.20", beta_rel_deg=(20.0, 160.0), sigma=(0.2, 0.2)),
    "stbd_sigma0.00": ScenarioDist("stbd_sigma0.00", beta_rel_deg=(-160.0, -20.0), sigma=(0.0, 0.0)),
    "stbd_sigma0.20": ScenarioDist("stbd_sigma0.20", beta_rel_deg=(-160.0, -20.0), sigma=(0.2, 0.2)),
}

# Extra sweeps used in the analysis (sigma beyond training range, no current).
SIGMA_SWEEP = {
    f"port_sigma{s:.2f}": ScenarioDist(f"port_sigma{s:.2f}", beta_rel_deg=(20.0, 160.0), sigma=(s, s))
    for s in (0.0, 0.1, 0.2, 0.3, 0.4)
}
