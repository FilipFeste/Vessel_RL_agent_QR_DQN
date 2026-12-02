"""Classical baseline: line-of-sight (LOS) guidance with a PID heading
controller (Fossen 2011, ch. 10). Optionally integral LOS (ILOS) to cancel the
steady-state cross-track error caused by current.

The baseline acts in the same environment as the agent, but outputs a
continuous yaw moment which is mapped onto the nearest discrete action level
so that both controllers have the same actuator authority.
"""
from __future__ import annotations

import numpy as np

from vessel_rl.env import GunnerusPathEnv
from vessel_rl.path import wrap


class LOSPIDController:
    # Gains: a first design from the linearised yaw dynamics Iz r_dot = Mz + b r
    # (Iz = Mrb66 + Ma66 = 5.46e7 kg m^2, b = -Dl66 - 0.5(Ma26+Ma62) u = +0.65e6,
    # i.e. open-loop unstable, at u = 5 m/s) with wn = 0.2 rad/s, zeta = 0.8
    # gives Kp = 2.2e6, Kd = 1.8e7. A small sweep (scripts/tune_baseline.py)
    # on the training distribution showed Kp = 4e6, Kd = 1e7 and a look-ahead
    # of 60 m (two ship lengths) to be clearly better with the 1 s zero-order
    # hold and quantised yaw moment, so those are the defaults.
    def __init__(self, env: GunnerusPathEnv, lookahead: float = 60.0, Kp: float = 4.0e6, Kd: float = 1.0e7,
                 Ki: float = 0.0, ilos_kappa: float = 0.0):
        self.env = env
        self.delta = lookahead
        self.Kp, self.Kd, self.Ki = Kp, Kd, Ki
        self.kappa = ilos_kappa  # ILOS integral gain (Borhaug et al. 2008)
        self.reset()

    def reset(self):
        self.e_int = 0.0  # ILOS cross-track integral state
        self.psi_int = 0.0  # PID heading-error integral

    def desired_heading(self, info) -> float:
        e = info["cross_track"]
        s = info["progress"]
        psi_p = self.env.path.psi_at(s)
        # ILOS: integral state augments the look-ahead law
        if self.kappa > 0:
            self.e_int += self.env.decision_dt * self.delta * e / (self.delta**2 + (e + self.kappa * self.e_int) ** 2)
        return wrap(psi_p - np.arctan2(e + self.kappa * self.e_int, self.delta))

    def act(self, info) -> int:
        psi_d = self.desired_heading(info)
        psi = info["psi"]
        r = info["nu"][2]
        err = wrap(psi_d - psi)
        self.psi_int += err * self.env.decision_dt
        Mz = self.Kp * err - self.Kd * r + self.Ki * self.psi_int
        a = np.clip(Mz / self.env.M_MAX, -1.0, 1.0)
        # Quantise to the agent's action levels: same actuator authority.
        return int(np.argmin(np.abs(self.env.ACTION_LEVELS - a)))


def run_baseline_episode(env: GunnerusPathEnv, ctrl: LOSPIDController, scenario=None, seed=None):
    obs, info = env.reset(seed=seed, options={"scenario": scenario} if scenario else None)
    ctrl.reset()
    total, errs, done = 0.0, [], False
    while not done:
        a = ctrl.act(info)
        obs, r, term, trunc, info = env.step(a)
        total += r
        errs.append(abs(info["cross_track"]))
        done = term or trunc
    return dict(ret=total, outcome=info.get("outcome", "timeout"), mean_abs_e=float(np.mean(errs)),
                max_abs_e=float(np.max(errs)), steps=env.step_count)


def make_baseline(env):
    """Scripted path-following reference for any setup: LOS-PID for the
    yaw-moment environments, the "offset 0" action for the heading-offset
    environment (v3), where the autopilot *is* LOS-PID."""
    if hasattr(env, "baseline_action"):  # v4/v5: offset changes, steer the offset back to 0
        return lambda info: env.baseline_action()
    if hasattr(env, "BASELINE_ACTION"):
        return lambda info: env.BASELINE_ACTION
    ctrl = LOSPIDController(env)
    ctrl.reset()
    return ctrl.act


def hard_starboard(env) -> int:
    return env.HARD_STARBOARD if hasattr(env, "HARD_STARBOARD") else len(env.ACTION_LEVELS) - 1
