# Crossing-vessel experiment: design (phase 2 of the project)

Implements the "Nytt eksperiment" table in CLAUDE.md with minimal changes to the pilot code.
The pilot is frozen at git tag `pilot-current` (results archived in `Resultater_pilot/`).

## What changed relative to the pilot

| Item | Pilot | Crossing experiment |
|---|---|---|
| Current | mean + OU fluctuations (hidden sigma) | none (U_c = 0) |
| Other vessel | none | one kinematic target ship crossing the path ahead, from port or starboard |
| Aleatoric source | unobservable current noise | **hidden intention** of the target: keep course/speed (p = 0.5), or one manoeuvre at a random time: course change +-30-60 deg (70 %) or speed x0.5 / x1.5 (30 %) |
| Epistemic lever | current direction sector | **target speed beyond the training range** (train 2-5 m/s, test 2-10 m/s), intention fixed |
| Observation | 10 features | 10 + 4: target relative position and relative velocity in own body frame, scaled by 500 m and 5 m/s; fixed "far" vector (3, 0, 0, 0) when absent or beyond 1500 m |
| Reward | Meyer path reward - 0.05 action change | same + collision -50 (ends episode, distance < 72 m = 2 ship lengths) + proximity -0.2 (216 - d)/72 inside 216 m |
| Cross-track termination | 100 m | 200 m (a detour of more than one safety radius must be allowed) |
| Checkpoint | final model | best by EvalCallback (10 episodes every 10k steps, training distribution) |
| Ensemble | 3-5 seeds | 5 seeds, value-scale check before inclusion |
| Training steps | 150k | 300k |

**Round 1 (archived in `results/crossing_round1/`)** used collision -20, proximity -0.1 from 144 m,
E_MAX 100 m and 200k steps. The agents learned path following (|e| 1.7 m without target) but never
avoided the target (collision rate 0.65-1.0, same as the target-blind baseline): a detour of more than
72 m sideways was cut off by the 100 m termination and cost about as much reward as the collision.
A scripted check (`scripts/check_avoidance_feasible.py`: LOS-PID plus hard starboard when the predicted
CPA is inside 1.5 R_SAFE) confirmed that avoidance is feasible with the adjusted limits (collision
0-10 %, at the cost of ~30 m mean |e|), so round 2 changes only the reward constants and E_MAX.

**Round 3 (`results/crossing_r3_p200/`, `results/crossing_r3_p500/`)** changed only the collision
penalty, to -200 and -500, at Filip's request. Training was bit-identical to round 2: the quantile Huber
loss gives sign-only gradients when the prediction is far from the target, so the size of a rare
terminal penalty never enters the updates (details in `RESULTS_crossing.md`). The default in
`vessel_rl/env_crossing.py` is still -50; the runs override it with `--collision-penalty`. A
diagnostic with `--reward-scale 0.1` (`results/crossing_diag_scale01_*`) did not help either.

Everything else (vessel, Discrete(7) yaw moment, M_MAX = 1.5e6 Nm, 1 s decisions, path generator,
LOS+PD baseline, QR-DQN hyper-parameters) is unchanged. The baseline ignores the target; it is the
path-following reference and its collision rate measures how "hot" the geometry is.

## Geometry (why the encounter is a genuine risk)

Crossing point at arc length 300-800 m; own ship reaches it at t_x = s/5.15 s (+-15 s random offset).
Target course = path tangent at the crossing point rotated by +-(45-135) deg; it starts speed * t_x
metres back along its own course. Without manoeuvres and with zero offset both ships arrive at the
crossing point at the same time. Measured with the target-blind baseline: collision rate 0.90 for fixed
intention, 0.70 with hidden intention (manoeuvres sometimes remove the conflict), 0 without target.

## Why this design should respond where the pilot did not

The pilot's lesson (CLAUDE.md): the amount of uncertainty must be tied to something the agent
observes. Here the hidden intention matters only while the target is close and ahead, which the
agent sees through the relative position/velocity features; hence sigma_ale should rise before the
closest point of approach and fall afterwards. For the epistemic test, speeds of 8-10 m/s produce
relative-velocity features outside the training range, as in Hoel et al.'s 15 -> 25 m/s test.

## Uncertainty definitions (checked against CLAUDE.md)

`vessel_rl/uncertainty.py` uses Clements' definitions: aleatoric = Var over quantiles of the
ensemble-mean quantile function; epistemic = per-quantile variance across members, averaged over
quantiles. The common alternative, std of the members' Q-values, is reported as `epi_q` as well.

## Tests and expectations (fixed before training; see `scripts/evaluate_crossing.py`)

1. sigma_ale vs time-to-CPA: high in the approach, low before the target is relevant, after passing
   and in no-target episodes.
2. Calibration: from 25 mid-episode states, 25 rollouts each with a fresh hidden intention; empirical
   std of the discounted return should track predicted sigma_ale (rank correlation, and magnitude).
3. sigma_epi should increase with target speed beyond 5 m/s, with intention fixed.
4. Collision rate, mean |e| and return on every set; whether high uncertainty coincides with collisions.

Known limitations to state in the paper: collision check at 1 s resolution; no COLREG; kinematic
target; fixed own speed (the agent cannot slow down, only turn).

---

# Setup v2: simplified crossing (decided with Filip, 16 Nov 2026)

## Why

After rounds 1-4 (see `RESULTS_crossing.md`) the picture was: path following is learned, collision
avoidance is not, the sparse collision penalty never reaches the value function, and the epistemic
estimate is dominated by a member offset present even without a target. Filip's assessment: the
variation the agent meets (random path, side, crossing angle, crossing point, timing, speed, intention)
is too large for the short training budget, and the setup was still shaped by the pilot. The research
question does not need any of that variation: aleatoric uncertainty needs *one* hidden source, and
epistemic uncertainty needs *one* lever (training progress, or an out-of-distribution input). Simple
over advanced (CLAUDE.md).

## Changes (all five, `vessel_rl/setups.py` selects v1 or v2)

| Item | v1 (rounds 1-4) | v2 |
|---|---|---|
| Path | random, 6 segments, +-25 deg turns | **straight** (`max_turn_deg = 0`), random heading |
| End of path | termination ("success") | **truncation**: the agent does not observe the remaining path length, so the value of a state must not depend on it (Pardo et al. 2018, *Time Limits in RL*). Collision and \|e\| > 200 m remain terminations |
| Encounter geometry | side random, angle 45-135 deg, crossing point 300-800 m | **from starboard, 90 deg, crossing point 550 m** |
| Still random | | target present (p = 0.8), speed 2-5 m/s, timing offset +-15 s, **hidden intention** (unchanged: none 50 %, else course +-30-60 deg or speed x0.5/x1.5 at a random time) |
| Path reward | exp(-\|e\|/20) | **exp(-\|e\|/50)**: a detour of one safety radius (72 m) keeps 24 % of the path reward instead of 3 %, so avoidance is affordable |
| Collision | -50 (rounds 3: -200/-500, no effect) | **-200**, episode ends |
| Proximity | -0.2 (216 - d)/72 per step | **-1.0 (216 - d)/72** per step: a dense signal that quantile regression learns (round 4 quick test) |
| Checkpoints | best model only | best model + checkpoint every 50k steps (for test 3b) |

Scripted check under the v2 reward (hidden-intention set, 30 episodes): LOS-PID (target-blind) return
-106, collision 0.87; LOS-PID + CPA rule return +1 to +18, collision 0.03-0.07 (margin 1.5-3 R_SAFE).
Avoidance now pays clearly. Without target: 208 for both.

The remaining variation is three-dimensional (speed, timing, intention), so the agent sees every
encounter type hundreds of times in 300k steps. The price is a more artificial scenario; the paper
states this openly (same approach as Clements' wind-on-the-edge gridworld and Hoel's fixed crossing).

## Tests and expectations for v2 (written before running)

1. **sigma_ale along the encounter** (unchanged): rises before CPA, falls after, lowest without target.
   Now with the hidden intention as the *only* unobserved factor, the peak should be sharper than in v1.
2. **Calibration** (unchanged): empirical std of the return over fresh intentions vs predicted sigma_ale.
   With a learned collision value, the empirical std should no longer be 15-80x the prediction.
3. **Epistemic, speed lever** (unchanged): sigma_epi vs target speed 2-10 m/s, intention fixed.
   Expect a rise beyond 5 m/s, *provided* the in-distribution level is low (see 3b).
   **3b. Epistemic vs training progress (new, `scripts/epistemic_vs_training.py`):** sigma_epi on
   training-distribution states should fall with training steps (50k -> 300k), and stay higher on
   10 m/s states. This is the "poorly trained" reading of epistemic uncertainty Filip wants to show.
4. **Performance:** collision rate clearly below the target-blind baseline (0.87) and ideally near the
   CPA rule (< 0.1); mean |e| below 10 m without target.

Procedure: quick test (3 seeds, 100k steps, ~10 min) to see whether avoidance appears at all, then one
full run (5 seeds, 300k steps). Reserve plan (CLAUDE.md) still applies on Friday 20 Nov.

---

# Setup v3: heading-offset action with an LOS-PD autopilot (decided with Filip, 16 Nov 2026)

## Why

The v2 quick test (3 seeds, 100k steps) learned the danger (Q before a collision fell from +70 to
about 0) but still collided in 73-77 % of the test episodes. Diagnosis in `RESULTS_crossing.md`: from a
state mid-encounter, continuing is worth about -130 and a scripted avoidance about -30, yet the network
predicts +10 to +21 for every action. The critic never sees successful avoidance because epsilon-greedy
exploration perturbs single 1 s yaw moments while every other step steers back to the path; an
avoidance manoeuvre needs 20-40 s of sustained turning.

Comparison with COLREGS_gym (Dalhaug 2026, PPO), which does learn avoidance in both masked and unmasked
runs, pointed to the action structure rather than the algorithm: there the agent commands a yaw rate
that is integrated into a heading reference held by an autopilot, with 5 s decisions. A random action
is a lasting course change. Woo & Kim (2020) use the same semi-MDP structure with a PID inner loop.

## Changes (`GunnerusCrossingEnvV3`, selected with `--setup v3`)

| Item | v2 | v3 |
|---|---|---|
| Action | Discrete(7) yaw moment, every 1 s | **Discrete(7) heading offset** -45..+45 deg in 15 deg steps, **every 5 s** |
| Inner loop | none | LOS + PD autopilot (baseline gains) at 1 s; offset 0 = LOS path following, offset != 0 = course "path direction + offset" held without LOS pull-back (with LOS + offset the largest reachable \|e\| would be 60 m < R_SAFE) |
| Observation | 14 | 15: + current offset / 45 deg |
| Reward | per 1 s | same terms, summed over the five 1 s sub-steps of a decision |
| Baseline | LOS-PID controller | the constant action "offset 0" (bit-identical to the v2 LOS-PID: return 197.9 / -158.0 on two check episodes) |
| Everything else | | unchanged (straight path, truncation at the path end, exp(-\|e\|/50), collision -200, proximity 1.0, scenarios V2) |

Deviation from CLAUDE.md's "Discrete(7) yaw moment": decided by Filip after the v2 diagnosis. The agent
is now the officer giving course orders, the autopilot steers. Path following is no longer learned by
the agent in this experiment; it is provided by the autopilot, and the agent learns *when and how much
to deviate*. QR-DQN and the uncertainty measures are unchanged.

Scripted check (hidden-intention set, 30 episodes): offset 0 collides 0.87 (return -106); CPA rule with
+45 deg offset collides 0.10 (return -15 / -6.5 for margins 1.5 / 2.5 R_SAFE). A uniformly random
policy avoids the collision in 37 % of episodes (v2: a random yaw moment essentially never does), so
exploration can now find the manoeuvre.

## Expectations for the quick test (3 seeds, 40k decisions = ~1000 episodes, written before running)

- Collision rate in test clearly below the 0.87 of offset 0; the CPA rule (0.10) is the reference.
- Q before a collision negative, and Q(hard starboard) > Q(keep going) mid-encounter.
- Mean |e| 10-30 m on encounter episodes (deviations are now the point), < 5 m without target.
Tests 1-4 and 3b as for v2. If the quick test shows avoidance, one full run with 5 seeds.

### v3 quick test result and the correction to v4

v3 quick test (3 seeds, 40k decisions, `results/crossing_v3_quick/`): the value function now sees the
danger (Q one decision before a collision -86 to -97, against about 0 in v2; mid-encounter Q about -45),
but the policy does not avoid: test collision 0.60-0.70, the same as "offset 0" on the same episodes,
and two of three best checkpoints hold offset 0 all the time. Q differs by only 1-5 between offsets.

Cause: in v3 the action is the *absolute* offset. As soon as the greedy policy chooses 0 again, the
autopilot returns to the path, so an exploratory turn lasts one decision (5 s), as in v2. This is not
the COLREGS_gym structure, where the action is a yaw *rate* integrated into a held heading reference.

**v4 (`GunnerusCrossingEnvV4`, `--setup v4`)**: the action is a *change* of the offset, Discrete(5) in
{-30, -15, 0, +15, +30} deg per 5 s decision, offset clipped to +-60 deg and held until changed.
"No change" with offset 0 is the LOS-PD baseline (bit-identical, checked). Offset 0 = LOS back to the
path, offset != 0 = course "path direction + offset". Everything else as in v3.

Exploration check (hidden-intention set, 40 episodes): epsilon-greedy around the baseline with
epsilon 0.05 collides 0.68 (baseline 0.87), with epsilon 0.2 0.28 (but 0.68 leave the corridor), so
random exploration now produces avoidance on its own. A purely random policy mostly leaves the corridor
(21/30), which is expected: it never steers back.

Expectations for the v4 quick test (3 seeds, 40k decisions): as for v3 (collision clearly below the
baseline on the same episodes; Q(turn starboard) > Q(no change) mid-encounter; |e| < 5 m without target).

### v4 quick result and v5: CPA/TCPA features (decided with Filip, 17 Nov 2026)

v4 quick test (3 seeds, 40k decisions): no avoidance (test collision 0.60-0.77 vs baseline 0.60 on the
same 30 episodes). Mid-encounter Q (target 350-400 m away) is -17 to +3 for all actions, the true
return of continuing about -160: the danger is learned only in the last decisions before contact.
The target is visible from t = 0 in every episode (initial distance 582-810 m, visibility 1500 m),
so the problem is not sensing range but that the risk is a nonlinear function of four relative-state
features that the network has to discover from about 1000 episodes.

**v5 (`GunnerusCrossingEnvV5`, `--setup v5`)** = v4 + two observation features, the classic
collision-risk measures used in maritime navigation and COLREG work: distance at the closest point of
approach d_CPA / 500 m and time to it TCPA / 120 s, both clipped to [0, 3], computed from the current
relative position and velocity (both ships assumed to keep course and speed). Separating ships: d_CPA =
current distance, TCPA = 0. No visible target: (3, 0). Observation 17 features. The hidden intention
stays hidden (CPA/TCPA change only after the target has manoeuvred), so the aleatoric source is
unchanged. The scripted CPA rule that avoids 90 % of collisions uses exactly these two numbers.
Example: with the target at 731 m, d_CPA = 91 m and TCPA = 121 s; the CPA drops below R_SAFE
100 s before contact. Baseline behaviour is identical to v4 (checked on 10 episodes).

Semi-long test: 3 seeds, 100k decisions (2.5x the quick tests). Expectations: test collision clearly
below the baseline on the same episodes; mid-encounter Q lower for "keep going" than for turning;
mean |e| < 5 m without target.
