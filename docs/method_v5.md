# Method and code: crossing experiment, setup v5

This document describes the complete pipeline behind the setup-v5 results: the theory each part rests
on, the code that implements it, and the commands that reproduce the results. It is written as source
material for the paper's Method section and as a reproduction guide. Setups v1-v4 are history
(`docs/design_crossing.md`, `RESULTS_crossing.md`). They appear here only where a v5 class inherits code
from them.

Contents:
1. Problem in one paragraph
2. Software stack and file map
3. Vessel model (mcsimpy wrapper)
4. Path, guidance and autopilot
5. Target ship and hidden intention
6. Observation
7. Action: heading-offset changes (semi-MDP)
8. Reward, termination and truncation
9. Scenario distributions (training and test)
10. Learning algorithm: QR-DQN
11. Ensemble and uncertainty decomposition
12. Training procedure
13. Evaluation: policies and tests
14. Reproduction
15. Design decisions and limitations to state in the paper

---

## 1. Problem in one paragraph

Own ship, R/V Gunnerus (3DOF manoeuvring model), follows a straight path at a fixed surge force. A
second vessel, the target, crosses the path from starboard at 90 deg. The geometry is set up so that,
without a manoeuvre, the two ships arrive at the crossing point at about the same time. The target has
a **hidden intention**: it either keeps course and speed, or makes one manoeuvre (a course or speed
change) at a random time. The agent observes the target's relative position and velocity, plus the
classic collision-risk measures CPA and TCPA, but never the intention. Every 5 s the agent changes a
heading offset, and an LOS-PD autopilot executes it. A K = 5 ensemble of QR-DQN agents learns this.
Return distributions are decomposed into **aleatoric** uncertainty (spread of the return distribution,
caused by the hidden intention) and **epistemic** uncertainty (disagreement between ensemble members,
caused by limited training or out-of-distribution inputs), following Clements et al.

## 2. Software stack and file map

| Component | Version (from `.venv`) |
|---|---|
| Python | 3.10.11 |
| mcsimpy | branch `preprocessor-integration`, commit `3348bf1` (`pip install git+https://github.com/NTNU-MCS/mcsimpy.git@3348bf1`) |
| gymnasium | 1.4.0 |
| stable-baselines3 / sb3-contrib | 2.9.2 / 2.9.2 |
| torch | 2.14.1+cpu |
| numpy / scipy | 2.2.6 / 1.15.3 |

`requirements.txt` lists the packages. mcsimpy is used unmodified.

Files used by v5, in dependency order:

| File | Role |
|---|---|
| `vessel_rl/path.py` | `Path` (arc-length sampled path, projection, signed cross-track error) and `generate_path` |
| `vessel_rl/current.py` | `OUCurrent`. In v5 the current speed is 0, so it returns zero velocity |
| `vessel_rl/scenarios.py` | Pilot scenario types. Imported by the base environment only |
| `vessel_rl/env.py` | `GunnerusPathEnv`: the mcsimpy wrapper, path-following observation, reward and termination (pilot code, frozen) |
| `vessel_rl/target.py` | `TargetShip` (kinematic point ship) and `Intention` |
| `vessel_rl/scenarios_crossing.py` | `CrossingScenario`, `CrossingDist` and the v2 distributions used by v5 (`TRAIN_V2`, `TEST_ALE_V2`, `TEST_NO_TARGET_V2`, `EPI_SPEEDS_V2`) |
| `vessel_rl/env_crossing.py` | Class chain `GunnerusCrossingEnv` -> `V2` -> `V3` -> `V4` -> **`GunnerusCrossingEnvV5`** (Section 3.2) |
| `vessel_rl/setups.py` | `get_setup("v5")` returns the environment class and the scenario distributions |
| `vessel_rl/baseline.py` | `make_baseline`, `hard_starboard` (scripted references), `LOSPIDController` (pilot) |
| `vessel_rl/uncertainty.py` | `QRDQNEnsemble` (action selection and Clements decomposition) and `value_scale_check` |
| `scripts/train_crossing.py` | Trains one QR-DQN member (one seed) |
| `scripts/train_all.py` | Starts K seeds in parallel processes |
| `scripts/keep_awake.py` | Runs a command while preventing Windows sleep |
| `scripts/evaluate_crossing.py` | Tests 1-4, figures, `summary.md`, `performance.csv`, `calibration.csv` |
| `scripts/epistemic_vs_training.py` | Test 3b: epistemic uncertainty against training steps |
| `scripts/diagnose_penalty.py` | Optional diagnostic: per-seed collision rate and predicted vs actual value before a collision |

## 3. Vessel model (mcsimpy wrapper)

### 3.1 Theory

`GunnerusManeuvering3DoF` is a 3DOF (surge, sway, yaw) manoeuvring model in Fossen's vectorial form:

```
eta_dot = R(psi) nu
M nu_r_dot + C(nu_r) nu_r + D(nu_r) nu_r = tau
```

- **eta** = [N, E, psi] is position and heading in NED.
- **nu** = [u, v, r] is the body-fixed velocity.
- **nu_r** = nu - nu_c is the velocity relative to the water. In v5 the current is zero, so nu_r = nu.
- **M** includes added mass. **C** includes the Coriolis and centripetal terms, among them the Munk
  moment (m22 - m11) u v that makes the hull directionally unstable. **D** is linear plus nonlinear
  damping.
- **tau** = [X, Y, N] holds the generalised forces. There are no wave loads in this model.

mcsimpy integrates the model with RK4 at a fixed step.

### 3.2 Code

The environment is built as a class chain. Each class adds one step of the design, and v5 needs the
whole chain:

| Class | File | What it adds (only the parts v5 uses) |
|---|---|---|
| `GunnerusPathEnv` | `env.py` | mcsimpy wrapper, 1 s yaw-moment step, path observation (10 features), path reward, cross-track termination |
| `GunnerusCrossingEnv` | `env_crossing.py` | Target ship, 4 target features, proximity and collision terms |
| `GunnerusCrossingEnvV2` | `env_crossing.py` | Path end becomes truncation. Softer path reward. Collision -200 and proximity coefficient 1.0 |
| `GunnerusCrossingEnvV3` | `env_crossing.py` | Autopilot (`_autopilot_action`), 5 s decisions, offset state |
| `GunnerusCrossingEnvV4` | `env_crossing.py` | Action = change of offset, held. `baseline_action` |
| `GunnerusCrossingEnvV5` | `env_crossing.py` | CPA and TCPA features (17-dimensional observation) |

**One 1 s simulation step** happens in `GunnerusPathEnv.step(a)`. The yaw-moment level `a` comes from
the autopilot (Section 4):

- tau = [FX, 0, a * M_MAX], with FX = 5.0e4 N and M_MAX = 1.5e6 Nm. The level `a` is one of
  ACTION_LEVELS = {-1, -0.5, -0.2, 0, 0.2, 0.5, 1}.
- Ten calls to `vessel.integrate(Uc=0, beta_c, tau)` with DT = 0.1 s, so 1 s with zero-order hold on tau.
- The fixed surge force gives a steady speed of about 5.15 m/s, called `OWN_SPEED`. Own ship cannot
  change speed.

**Reset:**
- The vessel starts at the first path point with heading psi0 + psi_offset and nu = [5, 0, 0].
- The path heading psi0 is uniform on [-pi, pi), and psi_offset is uniform on [-20, 20] deg.
- `max_steps` = 1.5 x nominal transit time = 360 s gives a timeout truncation.

Facts about the model (`docs/mcsimpy_findings.md`):
- **Yaw-moment limit.** M_MAX = 1.5e6 Nm is a design choice, because the model takes generalised
  forces and has no rudder model. A limit of 4e5 Nm was too small against the Munk moment.
- **Integration detail.** mcsimpy uses the stored nu inside the RK4 stages of eta_dot. The error is
  small, and the finding is documented, not fixed.

## 4. Path, guidance and autopilot

### 4.1 Path (`path.py`)

`generate_path(rng, length=1200, n_segments=6, max_turn_deg, psi0, ds=1)` builds a path with
piecewise-linear heading. v5 uses `max_turn_deg = 0`, which gives a **straight 1200 m line** with
random direction psi0.

- **Projection.** The closest sample is found by a global argmin over the samples.
- **Cross-track error.** e is the signed distance to the path tangent, positive to starboard.
- **Progress.** s is the arc length of the projected point.

### 4.2 LOS guidance and PD heading control (`GunnerusCrossingEnvV3._autopilot_action`)

The autopilot runs every 1 s within a 5 s decision. With offset o:

```
o == 0 :  psi_d = psi_p - atan(e / Delta)      (LOS guidance back to the path, Delta = 60 m)
o != 0 :  psi_d = psi_p + o                     (hold the course "path direction + offset")
Mz      = Kp * wrap(psi_d - psi) - Kd * r       (Kp = 4e6, Kd = 1e7)
a       = nearest level in ACTION_LEVELS to clip(Mz / M_MAX, -1, 1)
```

- **Where the gains come from.** They are the pilot's tuned LOS-PID baseline gains, from a
  linearised yaw model plus a small sweep (`vessel_rl/baseline.py`).
- **Why the deviation drops LOS.** With LOS plus an offset, the ship would settle where
  atan(e/Delta) = o, which means at most |e| = 60 m. That is less than the 72 m collision radius, so the
  ship could never get clear of the target.
- **Path following comes from the autopilot.** The agent decides when, and how much, to deviate.

## 5. Target ship and hidden intention (`target.py`, `scenarios_crossing.py`)

### 5.1 Kinematics

The target is a point with constant course and speed in NED. Course changes are rate-limited to
3 deg/s. It is stepped 10 x 0.1 s per 1 s step, inside `GunnerusCrossingEnv.step`.

### 5.2 Placement (`GunnerusCrossingEnv._after_path_reset`)

- **Crossing point.** p_x lies on the path at arc length cross_s = 550 m.
- **Target course.** The course is psi_p - 90 deg, so the target crosses from starboard to port.
- **Start position.** The target starts at p_x - speed * t_cross * [cos, sin](course), where
  t_cross = cross_s / OWN_SPEED + dt_offset.
- **Timing.** With dt_offset = 0 and no manoeuvre, both ships reach p_x at the same time. dt_offset is
  uniform on [-15, 15] s, so some encounters are close collisions and some are near misses.
- **Visibility.** The initial distance is 582-810 m. The target is visible (within 1500 m) from t = 0
  in every episode.

### 5.3 Hidden intention (aleatoric source)

The intention is sampled at reset and never observed:

| Probability | Intention |
|---|---|
| 0.5 | none: keep course and speed |
| 0.5 x 0.7 = 0.35 | course change of +-(30-60) deg, sign random, at t_man |
| 0.5 x 0.3 = 0.15 | speed x 0.5 or x 1.5, at t_man |

t_man is uniform on [0.3, 0.8] x t_cross.

## 6. Observation (17 features, `GunnerusCrossingEnvV5._observe`)

| # | Feature | Scaling | Source |
|---|---|---|---|
| 1-3 | u, v, r | u/5, v/1, r/0.05 | `GunnerusPathEnv._observe` |
| 4 | Cross-track error e | clip(e/50, -3, 3) | " |
| 5-6 | sin and cos of the heading error psi_p - psi | | " |
| 7 | Course error (path angle minus course over ground) | /pi | " |
| 8-9 | Look-ahead heading errors at 50 m and 150 m | /pi | " (on a straight path these equal the heading error) |
| 10 | Previous yaw-moment level, set by the autopilot | [-1, 1] | " |
| 11-12 | Target relative position in the body frame | /500 m | `GunnerusCrossingEnv._observe` |
| 13-14 | Target relative velocity in the body frame | /5 m/s | " |
| 15 | d_CPA | /500 m, clipped to 3 | `GunnerusCrossingEnvV5.cpa_tcpa` |
| 16 | TCPA | /120 s, clipped to 3 | " |
| 17 | Current heading offset o | /60 deg | `GunnerusCrossingEnvV5._observe` |

**Default when the target is absent** or farther than 1500 m: features 11-14 = (3, 0, 0, 0) and
features 15-16 = (3, 0), meaning "far, no approach".

**CPA and TCPA.** Both ships are assumed to keep their current course and speed. In NED, with
dp = p_target - p_own and dv = v_target - v_own:

```
TCPA  = - (dp . dv) / |dv|^2
d_CPA = |dp + dv * TCPA|                  if TCPA > 0
d_CPA = |dp|,  TCPA = 0                   if TCPA <= 0  (the ships are separating)
```

**Why these two features.** In setups v3-v4 the networks learned the danger only in the last
decisions before contact. The risk is a nonlinear function of features 11-14, and the networks had to
discover it from about 1000 episodes. CPA and TCPA put the risk in one number each. This applies the
pilot's lesson: the *amount* of uncertainty must be tied to something the agent observes. The intention
stays hidden, because CPA and TCPA change only once the target has actually manoeuvred.

## 7. Action: heading-offset changes (semi-MDP)

- **Action space.** Discrete(5). The action changes the offset by DELTAS_DEG = {-30, -15, 0, +15, +30}.
  The offset is clipped to +-60 deg and **held until changed**.
- **Decision interval.** One decision every 5 s (DECISION_S). The environment then runs five 1 s
  autopilot steps.
- **Baseline.** "No change" with offset 0 throughout is the LOS-PD baseline. It is bit-identical to
  the pilot's LOS-PID controller on the same episodes.

Theory: this is a semi-MDP, an option framework with a fixed-duration option. The agent is the
officer giving course orders, and the autopilot steers (as Woo & Kim, 2020, with a PID inner loop). The
step from a direct yaw moment (v2) to held course orders (v4/v5) was decisive for exploration:
- **With 1 s yaw-moment actions**, an epsilon-greedy random action is undone by the next greedy step,
  so a sustained 20-40 s avoidance turn never appears in the replay buffer.
- **With held offset changes**, a single random action is a lasting course change. Epsilon-greedy
  exploration then finds avoidance on its own: with epsilon = 0.05 around the baseline, the collision
  rate falls from 0.87 to 0.68.

The same structure is used in COLREGS_gym (Dalhaug 2026), where the agent commands a yaw rate that is
integrated into a heading reference.

## 8. Reward, termination and truncation

### 8.1 Reward

Per 1 s step, `GunnerusPathEnv.step` plus `GunnerusCrossingEnv.step`, with v2/v5 constants:

```
r_path  = (u cos(psi_p - psi) / U0 + 1) * exp(-|e| / 50) - 1        (Meyer et al.; U0 = 5 m/s)
r_act   = -0.05 * |a_t - a_{t-1}|                                   (a = yaw-moment level from the autopilot)
r_prox  = -1.0 * (R_PROX - d) / R_SAFE      if d < R_PROX           (R_SAFE = 72 m = 2 L, R_PROX = 216 m)
r_coll  = -200                              if d < R_SAFE           (terminates)
r_fail  = -10                               if |e| > 200 m          (terminates)
```

The decision reward is the **sum over the five 1 s steps**. It is discounted with gamma = 0.99 per
decision, which gives an effective horizon of about 100 decisions, or 500 s.

How the terms behave:
- **Path term.** It lies in about [-1, 1] and is near +1 on the path at full speed. The scale
  exp(-|e|/50) keeps 24 % of the path reward at a 72 m detour. In the pilot the scale was 1/20, which
  kept only 3 %.
- **Proximity term.** It is dense: at most -2 per step at d = 72 m. QR-DQN learns frequent signals, but
  not a rare terminal penalty on its own (Section 10.3).

### 8.2 Termination vs truncation

| Event | Type | Reason |
|---|---|---|
| Collision, d < 72 m | termination | real consequence |
| Leaving the corridor, \|e\| > 200 m | termination | real consequence |
| Reaching the end of the path (progress >= 1190 m) | **truncation** (`V2.step`) | the agent does not observe how much path is left, so the value of a state must not depend on it (Pardo et al., 2018, *Time Limits in RL*) |
| 360 s elapsed | truncation | time limit |

SB3 bootstraps through truncations and not through terminations. With termination at the path end,
identical observations would have very different values. The members then settled on different value
levels, which inflated the epistemic estimate.

## 9. Scenario distributions (`scenarios_crossing.py`)

All v5 distributions share the following settings, called `V2`:

| Setting | Value |
|---|---|
| Path | straight (`max_turn_deg = 0`), random direction |
| Side | starboard only |
| Crossing angle | 90 deg |
| Crossing point | 550 m |
| Timing offset | uniform on +-15 s |
| Initial heading offset | uniform on +-20 deg |

| Name | Target present | Target speed | Intention | Use |
|---|---|---|---|---|
| `TRAIN_V2` | p = 0.8 | U[2, 5] m/s | hidden (5.3) | training, EvalCallback, test-4 "train" set |
| `TEST_ALE_V2` | 1.0 | U[2, 5] | hidden | tests 1, 2 and 4 |
| `TEST_NO_TARGET_V2` | 0 | | | reference |
| `EPI_SPEEDS_V2["epi_speed{v}"]` | 1.0 | v in {2, 3, 4, 5, 6, 8, 10} | fixed: no manoeuvre | test 3 (2-5 in-distribution, 6-10 out of distribution) |

## 10. Learning algorithm: QR-DQN

### 10.1 Distributional RL

QR-DQN (Dabney et al., 2018) learns the return distribution Z(s, a) rather than only its mean. The
distribution is represented by N = 32 quantile values theta_i(s, a) at the midpoints
tau_hat_i = (2i - 1) / 2N. The Q-value is the mean of the quantiles, and the greedy action is
argmax_a Q(s, a).

### 10.2 Loss

Target quantiles come from a target network:

```
T theta_j = r + gamma * theta'_j(s', a*)     (0 at termination),   a* = argmax_a mean_j theta'_j(s', a)
```

The loss is the quantile Huber loss with kappa = 1, summed over i and averaged over j:

```
rho_tau(u) = | tau - 1{u < 0} | * L_kappa(u) / kappa,     u = T theta_j - theta_i
```

### 10.3 Consequence for reward design

For |u| > kappa the gradient depends only on the sign of u and on tau, not on |u|. Adam also
normalises gradient magnitudes. When predictions are far from a rare terminal value, the size of the
penalty therefore does not enter the updates: collision penalties of -50, -200 and -500 gave
bit-identical networks (rounds 2-3). Frequent, dense signals such as the proximity term are what moves
the estimate. This explains why v5 uses a dense proximity term.

### 10.4 Network and hyperparameters

`HPARAMS` in `train_crossing.py`, identical to the pilot:

| Hyperparameter | Value |
|---|---|
| Network | MLP 64-64 (ReLU), output 32 quantiles x 5 actions |
| Learning rate | 5e-4 (Adam) |
| Replay buffer / batch | 100 000 / 64 |
| learning_starts | 2 000 decisions |
| train_freq / gradient_steps | 4 / 1 |
| target_update_interval | 1 000 decisions |
| gamma | 0.99 per decision |
| Exploration | epsilon-greedy 1.0 -> 0.05, linear over the first 30 % of training |
| max_grad_norm | 10 |
| Device / threads | CPU, `torch.set_num_threads(1)` |

## 11. Ensemble and uncertainty decomposition (`uncertainty.py`)

K independently seeded members (seeds 0-4) stand in for posterior samples, as in Clements et al.
(2019/2020). Clements et al. use approximate Bayesian inference with two networks instead. Let
theta[k, i, a] be member k's i-th quantile for action a.

```
Q(a)              = mean_k mean_i theta[k, i, a]          ensemble-mean Q; the ensemble acts greedily on it
a*                = argmax_a Q(a)
aleatoric(a*)     = Var_i ( mean_k theta[k, i, a*] )      spread of the ensemble-mean return distribution
epistemic(a*)     = mean_i Var_k ( theta[k, i, a*] )      per-quantile disagreement (Clements' definition)
epistemic_q(a*)   = Var_k ( mean_i theta[k, i, a*] )      disagreement in Q (common "ensemble std"), also reported
```

All three are reported as standard deviations, in units of the discounted return.

**Value-scale check** (`value_scale_check`, the pilot criterion). A member is excluded if its mean
quantile spread, over a batch of states from random-policy episodes, exceeds 10x the median of the
other members. In the pilot this caught a diverged seed. All five v5 members pass, with spreads 26-37.

## 12. Training procedure (`train_crossing.py`, `train_all.py`)

For each seed:
- The training environment is `GunnerusCrossingEnvV5(TRAIN_V2)`, wrapped in `Monitor`, which logs
  return, length, outcome and min_dist to `monitor.csv`.
- **EvalCallback.** Every 10k decisions it runs 10 deterministic episodes on `TRAIN_V2` (env seed
  10000 + seed) and keeps the best checkpoint as `logs/seed{s}/best_model.zip`
  (`best_model_save_path`).
- **CheckpointCallback.** Every 50k decisions it saves `logs/seed{s}/ckpt_{steps}_steps.zip`.
- **Final model.** Saved as `models/qrdqn_final_seed{s}.zip`.

Final v5 run:
- 5 seeds x 150 000 decisions (3 500-4 100 episodes per seed), 5 processes in parallel.
- 66 min on a 4-core / 8-thread laptop, at about 38 decisions/s per process.

Learning pattern, the same in all seeds:
- **0-30k:** exploration. The agent collides in 0.31-0.34 of episodes and leaves the corridor in about
  0.3.
- **30-60k:** pure path following. Collision rises to 0.5-0.6.
- **From about 60k:** avoidance is learned. Collision falls to 0.05-0.11 and leaving the corridor to
  0.04-0.12 in the last 30k.
- Best checkpoints lie late in training.

## 13. Evaluation: policies and tests (`evaluate_crossing.py`, `epistemic_vs_training.py`)

### 13.1 Policies

| Name in output | Policy |
|---|---|
| `LOS-PID` | `make_baseline(env)`: steer the offset back to 0, then hold it there. With offset 0 throughout this is LOS-PD |
| `LOS-PID + CPA rule` | The baseline, plus +30 deg per decision while 0 < TCPA < 80 s and d_CPA < 1.5 R_SAFE. It is a crude feasibility reference, not a tuned COLREG controller |
| `QR-DQN ensemble` | Greedy on the ensemble-mean Q. Logs aleatoric, epistemic and epistemic_q every decision |
| `QR-DQN seed k` | Each member on its own, deterministic, on test_ale, no_target and epi_speed10 |

Every policy is evaluated on the **same scenarios**. Each set has a fixed scenario RNG
(2 000 000 + set index) and fixed environment seeds (60 000 + ...). N_EVAL = 20 episodes per set.

### 13.2 Tests

The expectations below were written down before running (`docs/design_crossing.md`).

1. **sigma_ale along the encounter** (test_ale). Each decision is binned by time relative to the
   episode's closest approach, t - t_CPA, in 10 s bins. The no-target mean is the reference.
   *Expectation:* high during the approach, low after passing and without a target.
2. **Calibration.**
   - Setup: 25 states, each reached by running the ensemble to a random time t0 in [0.2, 0.9] x
     t_cross. From each state, 25 rollouts on a deep copy of the environment.
   - Fresh intention per rollout: if the target has not yet manoeuvred, its intention is replaced by a
     new sample from the prior, conditioned on "no manoeuvre before t0" (`conditional_intention`,
     rejection sampling). If it has manoeuvred, the intention is already revealed and kept.
   - Compared: the empirical std of the discounted return against predicted sigma_ale, by Spearman
     correlation and by magnitude.
3. **Epistemic vs target speed.** Fixed intention, so no aleatoric source. Speeds 2-10 m/s, where 2-5
   is the training range. *Expectation:* sigma_epi rises beyond 5 m/s.
   - **3b (`epistemic_vs_training.py`).** sigma_epi at the 50k, 100k and 150k checkpoints, on a fixed
     set of states collected with the baseline policy (train, no_target, epi_speed10; about 400 states
     each). *Expectation:* it falls with training on training states and stays higher on 10 m/s states.
4. **Performance.** Collision rate, success, return, mean |e| and mean minimum distance per set and
   policy. It also compares maximum sigma per episode in collision and non-collision episodes.

### 13.3 Outputs (in `results/crossing_v5/`)

- `summary.md`, `performance.csv`, `calibration.csv`, `epistemic_vs_training.md`.
- `figures/`: `test1_uncertainty_vs_time_to_cpa.png`, `test1_uncertainty_vs_distance.png`,
  `test2_calibration.png`, `test3_epistemic_vs_speed.png`, `epistemic_vs_training.png`,
  `learning_curves.png`, `example_trajectories.png`.

## 14. Reproduction

From the repository root, with the repo-local `.venv` (Windows paths; use `python` on Linux):

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# training: 5 seeds x 150k decisions, about 66 min on 4 cores (keep_awake only matters on a laptop)
.\.venv\Scripts\python.exe scripts\keep_awake.py .\.venv\Scripts\python.exe scripts\train_all.py `
    --script train_crossing.py --seeds 0 1 2 3 4 --steps 150000 --out results/crossing_v5 --setup v5

# evaluation: tests 1-4 (about 30-60 min), then test 3b
$env:SETUP="v5"; $env:CROSSING_DIR="results/crossing_v5"
.\.venv\Scripts\python.exe scripts\evaluate_crossing.py
.\.venv\Scripts\python.exe scripts\epistemic_vs_training.py
```

- **Optional evaluation settings.** `N_EVAL`, `N_CAL_STATES`, `N_CAL_ROLLOUTS`, `SEEDS=0,1,2`
  (restrict members) and `USE_FINAL=1` (final models instead of best checkpoints). Diagnostic:
  `SETUP=v5 python scripts/diagnose_penalty.py crossing_v5:-200:1:1.0`.
- **Determinism.** Training is deterministic per seed on the same machine and library versions. Rounds
  2-3 reproduced `monitor.csv` bit for bit. Evaluation uses fixed seeds throughout.
- **Training logs.** `results*/logs/` is git-ignored because of its size. Keep a copy of
  `results/crossing_v5/` outside git, or allow it in `.gitignore`, so the models survive.

## 15. Design decisions and limitations to state in the paper

Decisions, with the evidence behind each:
- **Heading-offset actions** instead of a direct yaw moment (Section 7). This departs from the pilot.
  The agent no longer learns path following, because the autopilot provides it.
- **CPA and TCPA features.** Observable risk, as the pilot lesson requires.
- **Dense proximity penalty.** QR-DQN's loss ignores the size of rare terminal penalties (Section 10.3).
- **Truncation at the path end.** The agent does not observe the remaining path length.
- **A narrow scenario.** One side, one angle, one crossing point. Only target speed, timing and
  intention vary, which keeps the learning problem within the compute budget. Larsen et al. (2021)
  report that off-policy agents fail as scenario complexity grows.

Limitations:
- **COLREG is out of scope.** The agent's avoidance is not required to be COLREG-compliant (see
  Dalhaug 2026).
- **Simplified traffic.** The target is a kinematic point with one manoeuvre at most. There is a single
  encounter, own speed is fixed (the agent can only turn), and there is no current and no waves.
- **Coarse collision check.** It runs at 1 s resolution with a 72 m radius (2 ship lengths).
- **Ensemble as a posterior approximation.** The members differ only in seed. There are no randomised
  prior functions (RPF), which are future work, as in Hoel et al.
- **Aleatoric estimate out of distribution.** It is not reliable there. In test 3 the fixed-intention
  episodes are nearly deterministic, but sigma_ale stays at about 21-26.
- **Short training.** Training is short (150k decisions), and best checkpoints come late, so further
  training would probably change the numbers.
