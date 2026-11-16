"""Ocean current model: constant mean vector plus Ornstein-Uhlenbeck
fluctuations in the NED velocity components (stationary std sigma)."""
from __future__ import annotations

import numpy as np


class OUCurrent:
    """Current velocity in NED: V(t) = V_mean + xi(t), where each component of
    xi follows dxi = -xi/tau dt + sigma*sqrt(2/tau) dW, so that the stationary
    standard deviation of each component is exactly `sigma` [m/s].

    `tau` is the correlation time [s]. The process is advanced with the
    simulator time step and queried as (speed, direction) for mcsimpy.
    """

    def __init__(self, speed: float, direction: float, sigma: float, tau: float, dt: float, rng: np.random.Generator):
        self.v_mean = speed * np.array([np.cos(direction), np.sin(direction)])
        self.sigma = float(sigma)
        self.tau = float(tau)
        self.dt = float(dt)
        self.rng = rng
        self.xi = rng.normal(0.0, sigma, size=2) if sigma > 0 else np.zeros(2)

    def step(self) -> None:
        if self.sigma > 0:
            a = np.exp(-self.dt / self.tau)
            self.xi = a * self.xi + self.sigma * np.sqrt(1 - a * a) * self.rng.normal(size=2)

    @property
    def vector(self) -> np.ndarray:
        return self.v_mean + self.xi

    def polar(self) -> tuple[float, float]:
        v = self.vector
        return float(np.hypot(v[0], v[1])), float(np.arctan2(v[1], v[0]))
