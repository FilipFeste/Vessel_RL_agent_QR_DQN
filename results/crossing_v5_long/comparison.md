# Setup v5: 150k vs 375k training decisions

Three evaluations of the same v5 setup (5 seeds, identical hyperparameters, 50 episodes per set,
calibration 40 states x 25 rollouts, same fixed evaluation seeds):

| Column | Training | Ensemble members | Source |
|---|---|---|---|
| **150k best** | 150k decisions | best checkpoint per seed (130k-150k) | `results/crossing_v5/summary.md` |
| **375k best** | 375k decisions | best checkpoint per seed (180k, 200k, 250k, 320k, 340k) | `eval_best_ckpt/summary.md` |
| **375k final** | 375k decisions | final model per seed (all at 375k), `USE_FINAL=1` | `summary.md` |

The long run used `--exploration-steps 45000`, so epsilon decays over the same 45k decisions as in
the 150k run. The first 150k decisions reproduce the 150k run exactly (identical `monitor.csv`
episodes and identical test 3b values at 50k/100k/150k), so the long run is a pure continuation.
Training: 154 min for 5 seeds in parallel (41 decisions/s per process).

## Value-scale check (mean quantile spread on random-policy states)

| | 150k best | 375k best | 375k final |
|---|---|---|---|
| Seeds 0/1/2/3/4 | 40.8 / 34.7 / 30.8 / 42.7 / 34.7 | 40.8 / 43.2 / 37.6 / 75.1 / 56.4 | 36.4 / 30.9 / 27.6 / **89.2** / 24.9 |
| Excluded (> 10x median of others) | none | none | none |

Seed 3 at 375k has about 3x the spread of the other members. It passes the pre-set 10x criterion,
so it stays in the ensemble, but it inflates both uncertainty measures (see the assessment below).

## Test 4: performance (ensemble)

| Set | Metric | 150k best | 375k best | 375k final |
|---|---|---|---|---|
| train | collision | 0.06 | 0.04 | 0.08 |
| train | success | 0.86 | 0.94 | 0.90 |
| train | return | 75.0 | 83.5 | 82.9 |
| test_ale | collision | 0.04 | **0.02** | 0.04 |
| test_ale | success | 0.88 | 0.92 | 0.92 |
| test_ale | return | 42.4 | 52.8 | **58.8** |
| test_ale | mean abs e [m] | 17.4 | 16.8 | 16.2 |
| test_ale | mean min distance [m] | 119 | 125 | 137 |
| no_target | return | 212.0 | 216.1 | 220.1 |
| no_target | mean abs e [m] | 2.8 | 2.3 | **1.6** |

Baselines on test_ale (unchanged): LOS-PD collision 0.84, return -100.5; LOS-PD + CPA rule
collision 0.04, return -130.1. No_target LOS-PD: abs e 2.9 m.

Collision rate against target speed (intention fixed; training range 2-5 m/s):

| Speed [m/s] | 2 | 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|
| 150k best | 0 | 0 | 0 | 0 | 0.02 | 0.12 | 0.12 |
| 375k best | 0 | 0 | 0 | 0 | 0 | 0 | 0.12 |
| 375k final | 0 | 0 | 0 | 0 | 0 | **0.34** | **0.30** |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | 150k ale | 150k epi | 375k best ale | 375k best epi | 375k final ale | 375k final epi |
|---|---|---|---|---|---|---|
| -115 | 55.1 | 29.5 | 50.2 | 30.2 | 45.5 | 26.3 |
| -55 | 38.9 | 21.4 | 38.8 | 38.3 | 36.0 | 36.1 |
| -5 | 30.8 | 22.9 | 29.6 | 46.7 | 32.9 | 49.2 |
| +15 | 19.3 | 27.7 | 25.8 | 51.2 | 30.4 | 48.8 |
| +35 | 7.2 | 23.7 | 18.8 | 52.2 | 29.3 | 49.9 |
| +65 | 4.7 | 27.6 | 22.3 | 59.2 | 33.5 | 55.0 |
| +115 | 5.8 | 41.2 | 32.1 | 75.1 | 45.2 | 67.5 |
| no target | 2.1 | 13.8 | 1.4 | 35.6 | 1.6 | **5.5** |

Full 10 s resolution tables are in the three `summary.md` files.

## Test 2: calibration (40 states x 25 rollouts)

| | 150k best | 375k best | 375k final |
|---|---|---|---|
| Empirical std, mean | 37.1 | 33.5 | 38.1 |
| Predicted ale, mean | 48.1 | 44.8 | 42.1 |
| Ratio predicted / empirical | 1.29 | 1.34 | **1.11** |
| Spearman(empirical, ale) | **0.37** (p = 0.017) | 0.27 (p ~ 0.09) | 0.28 (p ~ 0.08) |
| Spearman(empirical, epi) | 0.02 | -0.27 | -0.24 |

p-values for the 375k columns are computed from rho and n = 40 (t-approximation); the script
does not print them.

## Test 3: uncertainty against target speed (intention fixed; training range 2-5 m/s)

| Speed [m/s] | 2 | 3 | 4 | 5 | 6 | 8 | 10 | epi(10) / mean epi(2-5) |
|---|---|---|---|---|---|---|---|---|
| 150k best, epi | 27.9 | 28.7 | 31.3 | 35.2 | 40.0 | 48.7 | 55.3 | 1.80 |
| 375k best, epi | 46.2 | 51.5 | 57.5 | 63.7 | 69.8 | 81.6 | 84.6 | 1.54 |
| 375k final, epi | 41.6 | 47.3 | 53.5 | 59.9 | 66.9 | 73.6 | 77.9 | 1.54 |
| 150k best, ale | 26.8 | 25.1 | 23.8 | 23.2 | 22.2 | 25.0 | 25.6 | |
| 375k best, ale | 33.7 | 33.4 | 33.8 | 35.4 | 37.5 | 43.7 | 48.9 | |
| 375k final, ale | 37.0 | 38.0 | 40.0 | 43.1 | 47.2 | 59.8 | 64.3 | |

## Test 3b: epistemic uncertainty against training length (common checkpoint for all members)

| Checkpoint | epi train | ale train | epi no_target | ale no_target | epi speed 10 | ale speed 10 |
|---|---|---|---|---|---|---|
| 50k | 13.0 | 40.9 | 14.6 | 9.8 | 14.8 | 49.5 |
| 100k | 19.1 | 60.0 | 13.1 | 5.3 | 40.9 | 62.4 |
| 150k | 21.9 | 60.7 | 11.0 | 2.1 | 51.4 | 55.9 |
| 200k | 25.9 | 55.9 | 9.0 | 2.2 | 70.6 | 50.9 |
| 250k | 32.6 | 53.5 | 7.9 | 1.7 | 90.2 | 56.8 |
| 300k | 31.0 | 46.1 | 7.6 | 1.7 | 78.1 | 55.2 |
| 350k | 30.5 | 41.7 | 7.0 | 1.5 | 71.1 | 58.6 |

Rows 50k-150k are identical to the 150k run (`results/crossing_v5/epistemic_vs_training.md`).

## Uncertainty in collision vs non-collision episodes (max over episode, all sets)

| | 150k best | 375k best | 375k final |
|---|---|---|---|
| Collision episodes (n) | 15 | 7 | 34 |
| ale: collision / no collision | 90.3 / 73.1 | 103.4 / 63.3 | 101.5 / 66.3 |
| epi: collision / no collision | 82.0 / 61.4 | 125.6 / 95.2 | 85.8 / 90.5 |

## Assessment

**What longer training improved**
- Performance on the training distribution and the aleatoric test set: higher return (+42 -> +59
  with final models), lower path error (abs e 1.6 m without a target, against 2.9 m for LOS-PD) and
  larger passing distance. Collision rates on test_ale (1-2 of 50 episodes) are within noise of each other.
- Epistemic uncertainty without a target: 5.5 with all members at 375k (lowest of the three). Test 3b
  shows it falling monotonically with training (14.6 -> 7.0). This is the expected behaviour
  for well-covered states.
- Mixing checkpoints from different training lengths inflates epi. The best-checkpoint ensemble
  gives epi 35.6 without a target against 5.5 for the final models. With long training, a common
  checkpoint for all members is the better choice.

**What did not improve or got worse**
- Test 1 after passing: with 150k, ale fell to about 5 after the encounter. With 375k it stays at 29-45 and
  rises towards the end of the episode, and epi rises through the whole episode. The ale peak at
  the start of the encounter is still there, but the "low after passing" half of the expectation no longer holds.
- Test 2: rank correlation fell from 0.37 (significant) to 0.28 (not significant at 0.05). The scale
  improved (ratio 1.11).
- Test 3: epi still rises monotonically with target speed and is highest where the final models
  collide (8-10 m/s, collision 0.30-0.34). But it rises nearly as steeply inside the training
  range, and ale is no longer flat (37 -> 64).
- Generalisation to faster targets got worse with the final models (collision 0.34 at 8 m/s, 0.30
  at 10 m/s). This is consistent with the members overfitting to the 2-5 m/s training speeds.
- Epi on training states (3b) still does not fall: it rises to about 31 at 250k and then plateaus.

**Probable contributors (not yet verified)**
- Seed 3 has about 3x the value scale of the other members at 375k. Its quantile spread raises ale
  and its distance from the other members raises epi, especially in states with few samples such
  as the return to the path after passing. A sensitivity run without seed 3 (`SEEDS=0,1,2,4`) would show how
  much of the change in test 1 is due to this one member. The exclusion criterion set in
  advance (10x) does not exclude it, so such a run can only be a sensitivity analysis, not the main result.
- After passing, the members may have learned different ways to return to the path. The
  return to the path is held by the autopilot in v5, so differences in when the deviation is
  reset give different values.

**Recommendation for the paper**
- Keep the 150k run (pre-specified protocol: best checkpoint, 150k decisions) as the main result.
- Report the 375k run as a follow-up on training length: performance improves, epi without a target
  falls with training, but the separation of uncertainty along the encounter does not become
  cleaner. Mixing checkpoints inflates epi, and a single member with a larger value scale dominates.
  Report this honestly as a limitation of a seed-only ensemble (no RPF) and short, single-scenario training.
