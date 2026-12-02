"""Gymnasium environment: path following with R/V Gunnerus (3DOF maneuvering
model from mcsimpy, pinned to commit 3348bf1) under ocean current.

Design (see CLAUDE.md and docs/design.md):
* Thin wrapper; mcsimpy is not modified.
* Constant surge force (50 kN -> ~5.1 m/s, the model's reference velocity).
  The agent controls the yaw moment with a discrete set of levels.
* One decision every `decision_dt` seconds = N inner RK4 steps of dt = 0.1 s.
* Observation and reward follow Meyer et al. (2019) without sensors:
  body velocities, cross-track error, heading/course error, look-ahead
  heading errors and the previous action. The current itself is NOT
  observed; the agent must infer it from drift.
"""
from __future__ import annotations

from typing import Any

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from mcsimpy.simulator.gunnerus import GunnerusManeuvering3DoF

from vessel_rl.current import OUCurrent
from vessel_rl.path import generate_path, wrap
from vessel_rl.scenarios import TRAIN, Scenario, ScenarioDist


class GunnerusPathEnv(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 10}

    # ---- physical / task constants -------------------------------------
    DT = 0.1  # mcsimpy integration step [s]
    FX = 5.0e4  # constant surge force [N] -> u ~ 5.1 m/s
    # Yaw moment limit [Nm]. Must dominate the destabilising Munk moment
    # -(Ma22 - Ma11) u v ~ 5.3e5 * v [Nm] (v in m/s) at u = 5 m/s, otherwise
    # neither the agent nor the baseline can recover from a sway velocity of
    # ~1 m/s. 1.5e6 Nm gives a steady turning radius of ~30 m, i.e. roughly
    # one ship length, which is a plausible hard-over rudder authority.
    M_MAX = 1.5e6
    ACTION_LEVELS = np.array([-1.0, -0.5, -0.2, 0.0, 0.2, 0.5, 1.0])
    U0 = 5.0  # velocity scale [m/s]
    R0 = 0.05  # yaw-rate scale [rad/s]
    E0 = 50.0  # cross-track scale [m]
    E_MAX = 100.0  # cross-track error that terminates the episode [m]
    LOOKAHEAD = (50.0, 150.0)  # look-ahead distances [m]
    GAMMA_E = 1.0 / 20.0  # Meyer: exp(-gamma_e |e|)
    GAMMA_R = 1.0  # Meyer: reward offset
    C_ACTION = 0.05  # penalty on action change
    FAIL_PENALTY = -10.0
    TAU_CURRENT = 20.0  # OU correlation time [s]

    def __init__(
        self,
        scenario_dist: ScenarioDist = TRAIN,
        decision_dt: float = 1.0,
        render_mode: str | None = None,
        path_kwargs: dict | None = None,
    ):
        super().__init__()
        self.scenario_dist = scenario_dist
        self.n_inner = int(round(decision_dt / self.DT))
        self.decision_dt = self.n_inner * self.DT
        self.render_mode = render_mode
        self.path_kwargs = dict(length=1200.0, n_segments=6, max_turn_deg=25.0)
        self.path_kwargs.update(scenario_dist.path_kwargs)
        if path_kwargs:
            self.path_kwargs.update(path_kwargs)

        self.action_space = spaces.Discrete(len(self.ACTION_LEVELS))
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(10,), dtype=np.float32)

        self.vessel = GunnerusManeuvering3DoF(self.DT)
        self.path = None
        self.current = None
        self.scenario: Scenario | None = None
        self.prev_action = 0.0
        self.t = 0.0
        self.step_count = 0
        self.max_steps = 0
        self.traj: list[np.ndarray] = []

    # ------------------------------------------------------------------
    def reset(self, *, seed: int | None = None, options: dict[str, Any] | None = None):
        super().reset(seed=seed)
        options = options or {}
        self.scenario = options.get("scenario") or self.scenario_dist.sample(self.np_random)
        sc = self.scenario
        self.path = generate_path(np.random.default_rng(sc.path_seed), psi0=sc.psi0, **self.path_kwargs)
        beta_c = wrap(sc.psi0 + sc.beta_rel)
        self.current = OUCurrent(sc.Uc, beta_c, sc.sigma, self.TAU_CURRENT, self.DT, self.np_random)

        self.vessel.reset()
        psi_init = wrap(sc.psi0 + sc.psi_offset)
        self.vessel.set_eta(np.array([self.path.xy[0, 0], self.path.xy[0, 1], psi_init]))
        self.vessel.set_nu(np.array([self.U0, 0.0, 0.0]))

        self.prev_action = 0.0
        self.t = 0.0
        self.step_count = 0
        nominal_T = self.path.length / self.U0
        self.max_steps = int(1.5 * nominal_T / self.decision_dt)
        self.traj = [self.vessel.get_eta()[:2].copy()]
        self._after_path_reset()  # hook for subclasses (e.g. placing a target ship)
        obs, info = self._observe()
        return obs, info

    def _after_path_reset(self):
        pass

    def step(self, action: int):
        a = float(self.ACTION_LEVELS[int(action)])
        tau = np.array([self.FX, 0.0, a * self.M_MAX])
        for _ in range(self.n_inner):
            self.current.step()
            Uc, beta_c = self.current.polar()
            self.vessel.integrate(Uc, beta_c, tau)
        self.t += self.decision_dt
        self.step_count += 1
        self.traj.append(self.vessel.get_eta()[:2].copy())

        obs, info = self._observe()
        e, psi_err = info["cross_track"], info["heading_err"]
        nu = self.vessel.get_nu()
        reward = (nu[0] * np.cos(psi_err) / self.U0 + self.GAMMA_R) * np.exp(-self.GAMMA_E * abs(e)) - self.GAMMA_R
        reward -= self.C_ACTION * abs(a - self.prev_action)
        self.prev_action = a

        terminated = False
        if abs(e) > self.E_MAX:
            terminated = True
            reward += self.FAIL_PENALTY
            info["outcome"] = "fail"
        elif info["progress"] >= self.path.length - 2 * self.U0 * self.decision_dt:
            terminated = True
            info["outcome"] = "success"
        truncated = self.step_count >= self.max_steps and not terminated
        if truncated:
            info["outcome"] = "timeout"
        info["action"] = a
        return obs, float(reward), terminated, truncated, info

    # ------------------------------------------------------------------
    def _observe(self):
        eta = self.vessel.get_eta()
        nu = self.vessel.get_nu()
        p = eta[:2]
        i = self.path.project(p)
        s = self.path.s[i]
        e = self.path.cross_track(p, i)
        psi_path = self.path.psi[i]
        psi_err = wrap(psi_path - eta[2])
        chi = eta[2] + np.arctan2(nu[1], nu[0])  # course over ground (through water + current drift)
        chi_err = wrap(psi_path - chi)
        la = [wrap(self.path.psi_at(s + d) - eta[2]) for d in self.LOOKAHEAD]
        obs = np.array(
            [
                nu[0] / self.U0,
                nu[1] / 1.0,
                nu[2] / self.R0,
                np.clip(e / self.E0, -3, 3),
                np.sin(psi_err),
                np.cos(psi_err),
                chi_err / np.pi,
                la[0] / np.pi,
                la[1] / np.pi,
                self.prev_action,
            ],
            dtype=np.float32,
        )
        info = {
            "cross_track": e,
            "heading_err": psi_err,
            "course_err": chi_err,
            "progress": s,
            "t": self.t,
            "pos": p.copy(),
            "psi": eta[2],
            "nu": nu.copy(),
            "current": self.current.vector.copy(),
        }
        return obs, info

    # ------------------------------------------------------------------
    def plot(self, ax=None, label="vessel", **kw):
        import matplotlib.pyplot as plt

        if ax is None:
            _, ax = plt.subplots(figsize=(6, 6))
        tr = np.array(self.traj)
        ax.plot(self.path.xy[:, 1], self.path.xy[:, 0], "k--", lw=1, label="path")
        ax.plot(tr[:, 1], tr[:, 0], label=label, **kw)
        sc = self.scenario
        v = self.current.v_mean
        c = self.path.xy[len(self.path.xy) // 2]
        ax.annotate("", xy=(c[1] + 150 * v[1], c[0] + 150 * v[0]), xytext=(c[1], c[0]),
                    arrowprops=dict(arrowstyle="->", color="tab:red"))
        ax.set_xlabel("East [m]")
        ax.set_ylabel("North [m]")
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_title(f"Uc={sc.Uc:.2f} m/s from {sc.side}, sigma={sc.sigma:.2f}")
        ax.legend()
        return ax

    def render(self):
        if self.render_mode != "rgb_array":
            return None
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(4, 4), dpi=80)
        self.plot(ax=ax)
        fig.canvas.draw()
        img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()
        plt.close(fig)
        return img
