"""Path following with one crossing target ship of hidden intention.

Extends GunnerusPathEnv with as few changes as possible (CLAUDE.md):
* no current,
* a kinematic TargetShip placed by CrossingScenario,
* four extra observation features: relative position and relative velocity
  of the target in own body frame, normalised; a fixed "far away" default when
  no target exists or it is out of range,
* reward: path-following reward as before, a large penalty on collision
  (distance < R_SAFE = 2 ship lengths) which ends the episode, and a mild
  proximity penalty inside 2 R_SAFE.
COLREG is out of scope.
"""
from __future__ import annotations

from typing import Any

import numpy as np
from gymnasium import spaces

from vessel_rl.env import GunnerusPathEnv
from vessel_rl.path import generate_path
from vessel_rl.path import wrap
from vessel_rl.scenarios_crossing import TRAIN_X, TRAIN_V2 as TRAIN_V2_DEFAULT, CrossingDist, CrossingScenario
from vessel_rl.target import TargetShip


class GunnerusCrossingEnv(GunnerusPathEnv):
    L_SHIP = 36.0  # Gunnerus length [m]
    R_SAFE = 2 * L_SHIP  # collision radius [m]
    R_PROX = 3 * R_SAFE  # proximity penalty starts here [m]
    R_OBS = 500.0  # distance scale for the observation [m]
    R_VISIBLE = 1500.0  # beyond this the target is reported as absent
    V_OBS = 5.0  # velocity scale [m/s]
    # First training round (collision -20, E_MAX 100 m, proximity from 2 R_SAFE)
    # produced agents that never avoided: a detour of > R_SAFE sideways was
    # cut off by the 100 m cross-track termination and cost about as much as
    # the collision. Hence: larger penalty, detours allowed up to 200 m, and a
    # stronger proximity gradient starting earlier.
    COLLISION_PENALTY = -50.0
    C_PROX = 0.2
    E_MAX = 200.0  # cross-track termination for this task (pilot: 100 m)
    FAR_OBS = np.array([3.0, 0.0, 0.0, 0.0], dtype=np.float32)

    def __init__(self, scenario_dist: CrossingDist = TRAIN_X, decision_dt: float = 1.0, render_mode=None, path_kwargs=None):
        super().__init__(scenario_dist, decision_dt, render_mode, path_kwargs)
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(14,), dtype=np.float32)
        self.target: TargetShip | None = None
        self.min_dist = np.inf

    # -- placement -------------------------------------------------------
    def _after_path_reset(self):
        sc: CrossingScenario = self.scenario
        self.target = None
        self.min_dist = np.inf
        if not sc.has_target:
            return
        p_x = self.path.point_at(sc.cross_s)
        psi_p = self.path.psi_at(sc.cross_s)
        course = psi_p + sc.side * sc.cross_angle
        t_x = sc.t_cross
        start = p_x - sc.speed * t_x * np.array([np.cos(course), np.sin(course)])
        self.target = TargetShip(start, course, sc.speed, sc.intention)

    # -- dynamics ----------------------------------------------------------
    def step(self, action: int):
        obs, reward, terminated, truncated, info = super().step(action)
        if self.target is not None:
            for _ in range(self.n_inner):
                self.target.step(self.DT)
            obs, info2 = self._observe()
            info.update(info2)
            d = info["target_dist"]
            self.min_dist = min(self.min_dist, d)
            if d < self.R_PROX:
                reward -= self.C_PROX * (self.R_PROX - d) / self.R_SAFE
            if d < self.R_SAFE:
                reward += self.COLLISION_PENALTY
                terminated, truncated = True, False
                info["outcome"] = "collision"
        info["min_dist"] = self.min_dist
        return obs, float(reward), terminated, truncated, info

    # -- observation ---------------------------------------------------------
    def _observe(self):
        obs, info = super()._observe()
        eta, nu = self.vessel.get_eta(), self.vessel.get_nu()
        feats = self.FAR_OBS
        info["target_dist"] = np.inf
        if self.target is not None:
            dp = self.target.pos - eta[:2]
            d = float(np.hypot(*dp))
            info["target_dist"] = d
            info["target_pos"] = self.target.pos.copy()
            if d <= self.R_VISIBLE:
                c, s = np.cos(eta[2]), np.sin(eta[2])
                Rt = np.array([[c, s], [-s, c]])  # NED -> body
                v_own_ned = np.array([c * nu[0] - s * nu[1], s * nu[0] + c * nu[1]])
                dp_b = Rt @ dp
                dv_b = Rt @ (self.target.velocity - v_own_ned)
                feats = np.array([dp_b[0] / self.R_OBS, dp_b[1] / self.R_OBS, dv_b[0] / self.V_OBS, dv_b[1] / self.V_OBS], dtype=np.float32)
        return np.concatenate([obs, feats]).astype(np.float32), info

    # -- plotting -----------------------------------------------------------
    def plot(self, ax=None, label="vessel", **kw):
        ax = super().plot(ax=ax, label=label, **kw)
        sc = self.scenario
        if self.target is not None:
            tr = np.array(self.target.traj)
            ax.plot(tr[:, 1], tr[:, 0], "r-", lw=1, label=f"target {sc.speed:.1f} m/s, {sc.intention.kind}")
            ax.plot(tr[0, 1], tr[0, 0], "r^")
            ax.legend(fontsize=7)
        ax.set_title(f"min dist {self.min_dist:.0f} m" if self.target is not None else "no target")
        return ax


class GunnerusCrossingEnvV2(GunnerusCrossingEnv):
    """Setup v2 (see docs/design_crossing.md, "Setup v2"). Differences from v1:

    * reaching the end of the path is a *truncation*, not a termination: the
      agent does not observe how much path is left, so the value of a state must
      not depend on it (Pardo et al. 2018, "Time Limits in RL"). Collision and
      leaving the corridor (|e| > E_MAX) are still terminations;
    * softer path reward exp(-|e|/50) instead of exp(-|e|/20), so that a detour
      of one safety radius does not cost almost all of the path reward;
    * collision -200 and a proximity penalty 1.0 (R_PROX - d)/R_SAFE per step, a
      dense signal that QR-DQN can learn (rounds 3-4).
    """
    GAMMA_E = 1.0 / 50.0
    COLLISION_PENALTY = -200.0
    C_PROX = 1.0

    def step(self, action: int):
        obs, reward, terminated, truncated, info = super().step(action)
        if info.get("outcome") == "success":
            terminated, truncated = False, True
        return obs, reward, terminated, truncated, info


class GunnerusCrossingEnvV3(GunnerusCrossingEnvV2):
    """Setup v3: the agent commands a heading offset from the LOS course, an
    autopilot (LOS + PD, the same law as the baseline) executes it.

    Motivation (decided with Filip, 16 Nov 2026, after comparing with
    COLREGS_gym / Dalhaug 2026): with a direct yaw-moment action and 1 s
    decisions, epsilon-greedy exploration never produces the 20-40 s of
    sustained turning that an avoidance manoeuvre needs, because every
    non-exploratory step pulls the ship back to the path. A heading offset is
    held by the autopilot until the agent changes it, so a single random action
    is a lasting course change (Woo & Kim 2020 use the same semi-MDP structure
    with a PID inner loop).

    * action: Discrete(7) offset in OFFSETS_DEG, decision every DECISION_S s,
    * offset 0 for the whole episode is exactly the LOS-PD baseline,
    * reward, termination, observation and scenarios as in v2, with the reward
      summed over the 1 s autopilot sub-steps of one decision; the observation
      gets the current offset (scaled) as a 15th feature,
    * scripted references: BASELINE_ACTION (offset 0) and HARD_STARBOARD (+45 deg).
    """
    OFFSETS_DEG = np.array([-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0])
    DECISION_S = 5.0
    BASELINE_ACTION = 3
    HARD_STARBOARD = 6
    LOOKAHEAD_LOS = 60.0
    KP, KD = 4.0e6, 1.0e7  # baseline gains

    def __init__(self, scenario_dist: CrossingDist = TRAIN_V2_DEFAULT, decision_dt: float = 1.0, render_mode=None, path_kwargs=None):
        super().__init__(scenario_dist, decision_dt, render_mode, path_kwargs)
        self.action_space = spaces.Discrete(len(self.OFFSETS_DEG))
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(15,), dtype=np.float32)
        self.offset = 0.0
        self.n_sub = int(round(self.DECISION_S / self.decision_dt))

    def reset(self, *, seed=None, options=None):
        self.offset = 0.0
        return super().reset(seed=seed, options=options)

    def _autopilot_action(self, info) -> int:
        """Desired heading -> PD yaw moment -> nearest moment level.

        offset == 0: LOS guidance back to the path (the baseline law).
        offset != 0: course = path direction + offset, held without the LOS
        pull-back, so the cross-track error grows until the agent returns to 0
        (with LOS + offset the largest reachable |e| would be only 60 m)."""
        e, s = info["cross_track"], info["progress"]
        psi_p = self.path.psi_at(s)
        psi_d = wrap(psi_p - np.arctan2(e, self.LOOKAHEAD_LOS)) if self.offset == 0.0 else wrap(psi_p + self.offset)
        err = wrap(psi_d - info["psi"])
        Mz = self.KP * err - self.KD * info["nu"][2]
        a = np.clip(Mz / self.M_MAX, -1.0, 1.0)
        return int(np.argmin(np.abs(self.ACTION_LEVELS - a)))

    def step(self, action: int):
        self.offset = float(np.deg2rad(self.OFFSETS_DEG[int(action)]))
        _, info = self._observe()
        total, terminated, truncated = 0.0, False, False
        for _ in range(self.n_sub):
            obs, r, terminated, truncated, info = super().step(self._autopilot_action(info))
            total += r
            if terminated or truncated:
                break
        info["offset_deg"] = float(np.rad2deg(self.offset))
        return obs, float(total), terminated, truncated, info

    def _observe(self):
        obs, info = super()._observe()
        return np.concatenate([obs, [self.offset / np.deg2rad(45.0)]]).astype(np.float32), info


class GunnerusCrossingEnvV4(GunnerusCrossingEnvV3):
    """Setup v4: like v3, but the action *changes* the heading offset, and the
    offset is held until the agent changes it again (as the integrated yaw-rate
    command in COLREGS_gym). In v3 the action was the absolute offset, so as
    soon as the greedy policy chose 0 again the autopilot steered straight back
    to the path: a random exploratory turn lasted one decision (5 s) only.

    * action: Discrete(5), offset change in DELTAS_DEG, offset clipped to
      +-OFFSET_MAX_DEG, decision every 5 s,
    * "no change" with offset 0 for the whole episode is the LOS-PD baseline,
    * offset 0 means LOS guidance back to the path; offset != 0 means the
      course "path direction + offset" (as in v3).
    """
    DELTAS_DEG = np.array([-30.0, -15.0, 0.0, 15.0, 30.0])
    OFFSET_MAX_DEG = 60.0
    BASELINE_ACTION = 2  # no change (offset stays 0)
    HARD_STARBOARD = 4   # +30 deg per decision

    def __init__(self, scenario_dist: CrossingDist = TRAIN_V2_DEFAULT, decision_dt: float = 1.0, render_mode=None, path_kwargs=None):
        super().__init__(scenario_dist, decision_dt, render_mode, path_kwargs)
        self.action_space = spaces.Discrete(len(self.DELTAS_DEG))

    def baseline_action(self) -> int:
        """Scripted reference: steer the offset back towards 0 (then LOS-PD)."""
        off = np.rad2deg(self.offset)
        return int(np.argmin(np.abs(off + self.DELTAS_DEG)))

    def step(self, action: int):
        new = np.clip(np.rad2deg(self.offset) + self.DELTAS_DEG[int(action)], -self.OFFSET_MAX_DEG, self.OFFSET_MAX_DEG)
        return self._run_decision(float(np.deg2rad(new)))

    def _run_decision(self, offset: float):
        self.offset = offset
        _, info = self._observe()
        total, terminated, truncated = 0.0, False, False
        for _ in range(self.n_sub):
            obs, r, terminated, truncated, info = GunnerusCrossingEnvV2.step(self, self._autopilot_action(info))
            total += r
            if terminated or truncated:
                break
        info["offset_deg"] = float(np.rad2deg(self.offset))
        return obs, float(total), terminated, truncated, info

    def _observe(self):
        obs, info = GunnerusCrossingEnvV2._observe(self)
        return np.concatenate([obs, [self.offset / np.deg2rad(self.OFFSET_MAX_DEG)]]).astype(np.float32), info


class GunnerusCrossingEnvV5(GunnerusCrossingEnvV4):
    """Setup v5: v4 plus the two classic collision-risk features, the distance
    at the closest point of approach (CPA) and the time to it (TCPA), computed
    from the *current* relative position and velocity (both ships assumed to
    keep course and speed). The hidden intention stays hidden: CPA/TCPA change
    only after the target has manoeuvred.

    Motivation: the v3/v4 networks learned the danger only in the last
    decisions before contact. The risk is a nonlinear function of the four
    relative-state features, which the network has to discover from about
    1000 episodes; CPA/TCPA make it one observed number each (CLAUDE.md
    principle: the amount of risk must be tied to something the agent observes).

    Features (appended before the offset feature):
      d_cpa / R_OBS, clipped to [0, 3];  tcpa / TCPA_SCALE, clipped to [0, 3].
    If the ships are separating (tcpa < 0) the CPA is the current distance and
    tcpa = 0. Without a visible target: (3, 0), i.e. "far, no approach".
    """
    TCPA_SCALE = 120.0  # [s]
    FAR_CPA = np.array([3.0, 0.0], dtype=np.float32)

    def __init__(self, scenario_dist: CrossingDist = TRAIN_V2_DEFAULT, decision_dt: float = 1.0, render_mode=None, path_kwargs=None):
        super().__init__(scenario_dist, decision_dt, render_mode, path_kwargs)
        self.observation_space = spaces.Box(-np.inf, np.inf, shape=(17,), dtype=np.float32)

    def cpa_tcpa(self):
        """Return (d_cpa [m], tcpa [s]) or None if no visible target."""
        if self.target is None:
            return None
        eta, nu = self.vessel.get_eta(), self.vessel.get_nu()
        dp = self.target.pos - eta[:2]
        if np.hypot(*dp) > self.R_VISIBLE:
            return None
        c, s = np.cos(eta[2]), np.sin(eta[2])
        v_own = np.array([c * nu[0] - s * nu[1], s * nu[0] + c * nu[1]])
        dv = self.target.velocity - v_own
        vv = float(dv @ dv)
        t = -float(dp @ dv) / vv if vv > 1e-9 else 0.0
        if t <= 0.0:
            return float(np.hypot(*dp)), 0.0
        return float(np.linalg.norm(dp + dv * t)), t

    def _observe(self):
        obs, info = GunnerusCrossingEnvV2._observe(self)
        ct = self.cpa_tcpa()
        if ct is None:
            risk = self.FAR_CPA
            info["d_cpa"], info["tcpa"] = np.inf, 0.0
        else:
            info["d_cpa"], info["tcpa"] = ct
            risk = np.array([min(ct[0] / self.R_OBS, 3.0), min(ct[1] / self.TCPA_SCALE, 3.0)], dtype=np.float32)
        return np.concatenate([obs, risk, [self.offset / np.deg2rad(self.OFFSET_MAX_DEG)]]).astype(np.float32), info
