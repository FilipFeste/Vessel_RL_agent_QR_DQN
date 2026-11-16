# Findings in mcsimpy (branch `preprocessor-integration`, commit `3348bf1`)

Measured with `scripts/explore_gunnerus.py` and `scripts/diagnose_current_term.py`
on `GunnerusManeuvering3DoF`, dt = 0.1 s, RK4.

## Model characterisation

| Quantity | Value |
|---|---|
| RK4 steps/s (one core, i7-1165G7) | ~5 700 |
| Surge force for reference speed (5.14 m/s) | 50 kN (u_ss = 5.15 m/s) |
| Surge force 100 kN / 200 kN | u_ss = 7.4 / 10.6 m/s |
| Yaw inertia Mrb66 + Ma66 | 5.46e7 kg m^2 |
| Linear yaw damping Dl66 | 1.95e6 N m s |
| Added-mass coupling 0.5 (Ma26 + Ma62) | -5.2e5 kg m |
| Steady turn, Fx = 50 kN, Mz = 0.5e6 / 1.0e6 / 1.5e6 Nm | R = 56 / 35 / ~30 m, U drops to 2.5 / 1.9 / ~1.6 m/s |

## Finding 1: current-induced yaw is directional instability, not a bug in the current term

CLAUDE.md suspected `Crb @ nu` (absolute velocity) of causing the vessel to turn and
circle under side current with zero yaw moment. Verification:

1. **Open loop is unstable without any current.** With Fx = 50 kN and Mz = 0 the ship goes
   straight only because the state is perfectly symmetric. The linearised yaw equation at
   u = 5 m/s is `Iz r_dot = Mz - Dl66 r - 0.5(Ma26+Ma62) u r + ...` and the net linear
   coefficient is `-1.95e6 + 2.6e6 = +0.65e6 > 0`, i.e. the straight-line motion is
   unstable (a classical Dieudonne-spiral-unstable hull). The tiny asymmetry introduced by
   a side current triggers the divergence; the vessel then settles in a stable limit turn
   of ~1.9-2.8 deg/s regardless of current speed (0.2 or 0.5 m/s give the same rate).
   A yaw moment of 50 kNm alone already produces a 2 deg/s steady turn.
2. **Replacing `Crb @ nu` by `Crb @ nu_r` changes almost nothing.** With a PD heading
   controller holding psi = 0 at 0.3 m/s side current, the steady yaw moment needed is
   -327 Nm (original) vs -336 Nm (variant); open-loop drift after 300 s is -142.9 vs
   -143.6 deg. The rigid-body Coriolis matrix with Mrb22 = Mrb11 and no coupling gives
   zero yaw moment either way; only the Ma term differs between nu and nu_r, and that
   term is already evaluated at nu_r.
3. **With a heading controller the current lever is clean.** Steady-state heading error
   0.01 deg, sway velocity equal to the current component, no spurious moment.

**Decision (Filip, 16 Nov 2026): document only, do not modify mcsimpy.** The environment
uses the class unchanged. The closed-loop controller (baseline or agent) is what makes the
task well posed; this is physically normal for a directionally unstable hull.

Note for completeness: in Fossen's formulation with a constant irrotational current,
`Crb(nu) nu` should strictly be `Crb(nu_r) nu_r` only if the model is written in relative
velocity throughout; mcsimpy follows the "absolute rigid-body, relative hydrodynamic"
split, which is also an accepted formulation (Fossen 2011, sec. 8.3). Worth an issue for
clarification, not a bug.

## Finding 2: `eta_dot` uses the stored `self._nu` inside RK4 stages

`GunnerusManeuvering3DoF.x_dot` computes `eta_dot = Rz(eta[2]) @ self._nu` instead of
`Rz(eta[2]) @ nu` (the local stage velocity). The kinematic part of RK4 therefore
degenerates to a forward-Euler-like update of position with the start-of-step velocity
(heading still uses the stage heading). The kinetics are unaffected. With dt = 0.1 s and
U ~ 5 m/s the position error per step is O(dt^2 * nu_dot) ~ 1e-3 m; negligible for our
purposes but should be reported as an issue (one-token fix).

## Other limitations relevant to the RL study

- No wave loads in the 3DOF maneuvering model.
- Generalised forces (tau) instead of a propeller/rudder model: no rudder stall, no
  speed-dependent rudder authority. We cap the yaw moment at 1.5e6 Nm (one-ship-length
  steady turning radius) and keep surge force constant at 50 kN.
- The Munk moment `-(Ma22 - Ma11) u v` ~ 5.3e5 * v [Nm] at u = 5 m/s is large. A yaw
  authority of 4e5 Nm (first attempt) made the task infeasible for both the baseline and
  the agent; see `docs/design.md`.
- `vessel.set_eta` / `set_nu` store the given array by reference; the environment always
  passes fresh arrays.

## Issues to file in NTNU-MCS/mcsimpy

1. `eta_dot` uses `self._nu` instead of the stage velocity `nu` in `GunnerusManeuvering3DoF.x_dot`.
2. Clarify / document the `Crb @ nu` vs `Crb @ nu_r` convention and the open-loop directional
   instability of the Gunnerus 3DOF parameters (a warning in the docstring would save users time).
