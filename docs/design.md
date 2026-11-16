# Design of the environment, baseline, agent and uncertainty experiment

Every choice below follows CLAUDE.md; deviations and additions are marked **(new)**.

## Vessel and simulator

- `mcsimpy` pinned to `3348bf1`, `GunnerusManeuvering3DoF`, unmodified; RK4 at dt = 0.1 s.
- Constant surge force Fx = 50 kN, which gives the model's reference speed (5.15 m/s). The agent
  does not control speed; path following at service speed is the task (as in LOS guidance).
- Control input: yaw moment Mz = a * M_MAX with M_MAX = 1.5e6 Nm **(new, calibrated)**.
  A first value of 4e5 Nm was too small: the destabilising Munk moment of the added mass,
  -(Ma22 - Ma11) u v ~ 5.3e5 v Nm, exceeded the control authority as soon as |v| > 0.75 m/s,
  and neither the baseline nor any agent could recover (see `scripts/tune_baseline.py` history
  in `docs/mcsimpy_findings.md`). 1.5e6 Nm corresponds to a steady turning radius of about one
  ship length, a plausible hard-over rudder.

## Task

- Random gentle paths: 1200 m, six 200 m segments with a constant turn rate per segment of
  +-25 deg/segment, so the tangent angle is C1 and the minimum radius is ~460 m. The path heading
  is uniformly random. The gentle curvature keeps the current direction *relative to the path*
  approximately constant within an episode, which is what makes the held-out current sector a
  clean epistemic lever (CLAUDE.md).
- Initial state: on the path start, heading offset U(-20, 20) deg, u = 5 m/s.
- Ocean current: mean speed U(0.1, 0.5) m/s, direction relative to the initial path tangent
  `beta_rel`, plus Ornstein-Uhlenbeck fluctuations of the NED velocity components with stationary
  std sigma and correlation time 20 s. sigma is sampled U(0, 0.2) m/s in training.
- Episode ends with *success* when the projection reaches the end of the path, *fail* when
  |e| > 100 m (penalty -10), or *timeout* after 1.5x the nominal transit time.

## Observation (Meyer et al. 2019, without sensors), 10-dim

`[u/5, v, r/0.05, clip(e/50), sin(psi_err), cos(psi_err), chi_err/pi, la50/pi, la150/pi, a_prev]`

- `psi_err` = path tangent minus heading at the projection point; `chi_err` the same for the
  course over ground (includes current drift, so the agent can crab) **(new)**;
- `la50`, `la150`: heading error to the path tangent 50 m and 150 m ahead (look-ahead information,
  replaces Meyer's path-curvature features);
- `a_prev`: previous normalised action, to let the agent smooth its control.
- The current is **not** observed. It must be inferred from v, chi_err and drift.

## Action: Discrete(7)

`a in {-1, -0.5, -0.2, 0, 0.2, 0.5, 1}` times M_MAX. Discrete because QR-DQN needs it; seven levels give
fine control near zero and full authority at the ends. One decision per second (10 RK4 steps).

## Reward (Meyer et al. 2019)

`r = (u cos(psi_err)/U0 + gamma_r) exp(-gamma_e |e|) - gamma_r - c |a - a_prev|`
with gamma_r = 1, gamma_e = 1/20 m^-1, c = 0.05. r in [-1.1, 1]; per-step maximum when on the path
and aligned. The action-change penalty **(new)** discourages chattering between discrete levels.

## Baseline: LOS + PID

Look-ahead LOS (Fossen 2011) with Delta = 60 m (two ship lengths) and a PD heading controller
Kp = 4e6, Kd = 1e7 (Ki and ILOS available but off). The baseline runs in the same environment with
the same 1 s hold and the same quantised actions, so the comparison is on equal actuator terms.
It reaches 100 % success on the training distribution (mean |e| ~ 6 m), which validates the
environment (phase 4 of the plan).

## Agent: QR-DQN (sb3-contrib)

MLP 64-64, 32 quantiles, lr 5e-4, buffer 1e5, batch 64, gamma 0.99, train every 4 steps, target
update every 1000 steps, epsilon 1.0 -> 0.05 over 30 % of training, 150k steps per seed (short
budget agreed on 16 Nov 2026). Five seeds (0-4) trained independently on the same distribution with
different environment and network seeds; the final model (not the best checkpoint) is kept. Seed 0
diverged late in training and is excluded from the ensemble by an explicit criterion (see RESULTS.md),
so the reported ensemble has K = 4.

## Uncertainty (Clements et al. 2019)

With theta[k, i, a] the i-th quantile of member k for action a, at the ensemble-greedy action a*:

- aleatoric variance = Var_i( mean_k theta[k, i, a*] )  (spread of the ensemble-mean quantile function)
- epistemic variance = mean_i Var_k( theta[k, i, a*] )  (member disagreement per quantile)

Both reported as standard deviations in return units. Known simplification: seeds instead of a
posterior; with K = 3 the epistemic estimate is noisy and biased low.

## Experiment: 2x2 matrix plus sweeps

| | sigma = 0 | sigma = 0.2 (top of training range) |
|---|---|---|
| current from port (trained sector, 20-160 deg) | in-dist | aleatoric lever |
| current from starboard (held-out, -160 to -20 deg) | epistemic lever | both |

Plus a sigma sweep 0-0.4 (beyond training) on the port side. Metrics: success rate, return,
mean |e|, aleatoric std, epistemic std, ensemble action disagreement, and the Spearman correlation
between each uncertainty and |e| over all test steps. Twenty episodes per cell, with the same
scenarios and noise realisations for every policy.

Expected: aleatoric std grows with sigma; epistemic std grows on the starboard side. A negative
result (e.g. the network has learned the port/starboard mirror symmetry so starboard is not
"out of distribution" for it) is a valid outcome and is discussed in RESULTS.md.
