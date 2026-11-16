"""Random gentle path generation and path geometry (cross-track error,
heading error, look-ahead heading)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def wrap(a):
    """Wrap angle to [-pi, pi)."""
    return (a + np.pi) % (2 * np.pi) - np.pi


@dataclass
class Path:
    """Arc-length parametrised path sampled every `ds` metres.

    xy[i] is the NED position at arc length s[i]; psi[i] is the tangent angle.
    """

    xy: np.ndarray  # (n, 2)
    psi: np.ndarray  # (n,)
    s: np.ndarray  # (n,)
    ds: float

    @property
    def length(self) -> float:
        return float(self.s[-1])

    def project(self, p: np.ndarray) -> int:
        """Index of the closest path sample to point p (global search; the
        path is short so this is cheap and robust)."""
        d2 = np.sum((self.xy - p) ** 2, axis=1)
        return int(np.argmin(d2))

    def cross_track(self, p: np.ndarray, i: int) -> float:
        """Signed cross-track error at sample i. Positive = starboard of path
        (right of the tangent in NED, z down)."""
        t = np.array([np.cos(self.psi[i]), np.sin(self.psi[i])])
        d = p - self.xy[i]
        return float(t[0] * d[1] - t[1] * d[0])

    def psi_at(self, s: float) -> float:
        """Tangent angle at arc length s (clamped to path)."""
        i = int(np.clip(round(s / self.ds), 0, len(self.s) - 1))
        return float(self.psi[i])

    def point_at(self, s: float) -> np.ndarray:
        i = int(np.clip(round(s / self.ds), 0, len(self.s) - 1))
        return self.xy[i]


def generate_path(
    rng: np.random.Generator,
    length: float = 1200.0,
    n_segments: int = 6,
    max_turn_deg: float = 25.0,
    psi0: float | None = None,
    ds: float = 1.0,
) -> Path:
    """Gentle random path: the tangent angle is piecewise-linear in arc
    length (constant turn rate per segment), so the path is C1 and its
    curvature is bounded by max_turn / segment_length.

    With length 1200 m, 6 segments and +-25 deg per segment the minimum turn
    radius is 200/0.44 ~ 460 m, well above Gunnerus' ~60 m tactical radius.
    """
    if psi0 is None:
        psi0 = rng.uniform(-np.pi, np.pi)
    seg_len = length / n_segments
    turns = np.deg2rad(rng.uniform(-max_turn_deg, max_turn_deg, size=n_segments))
    # Heading change is applied continuously within each segment.
    n = int(round(length / ds)) + 1
    s = np.arange(n) * ds
    psi = np.empty(n)
    xy = np.zeros((n, 2))
    psi_prev = psi0
    for k in range(n):
        seg = min(int(s[k] // seg_len), n_segments - 1)
        frac = (s[k] - seg * seg_len) / seg_len
        psi[k] = psi0 + turns[:seg].sum() + turns[seg] * frac
    for k in range(1, n):
        mid = 0.5 * (psi[k - 1] + psi[k])
        xy[k] = xy[k - 1] + ds * np.array([np.cos(mid), np.sin(mid)])
    return Path(xy=xy, psi=wrap(psi), s=s, ds=ds)
