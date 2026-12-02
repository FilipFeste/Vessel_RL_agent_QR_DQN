# Replication with independent seeds (ensemble B): plan and criteria

Written 22 Nov 2026, **before** ensemble B was evaluated. Training of ensemble B started the same day;
training does not compute any of the test quantities below. The criteria must not be changed after
the evaluation has been run.

**Status of the criteria: confirmed by Filip on 22 Nov 2026, before ensemble B was evaluated.**
A first proposal was relaxed the same day, also before any evaluation of B (see "Revision" below).

## Purpose

The v5 results (`results/crossing_v5/summary.md`) come from one draw of five ensemble members
(seeds 0-4). Training is deterministic per seed: the 375k run, trained from scratch on 20 Nov,
has bit-identical weights to the 17 Nov run at 50k, 100k and 150k decisions for all five seeds,
and identical evaluation curves up to 150k. A reproduction with the same seeds would therefore add
nothing. The open question is whether the results are a property of the method or of these
particular five members. Ensemble B answers it with five new seeds.

## Setup

Identical to v5 except the seeds:
- Seeds 5, 6, 7, 8, 9. 150 000 decisions each. Default exploration (epsilon over the first 45k
  decisions, as in v5). Best checkpoint per seed (10 evaluation episodes every 10k decisions).
- Evaluation: `evaluate_crossing.py` with `SETUP=v5`, `N_EVAL=50`, `N_CAL_STATES=40`,
  `N_CAL_ROLLOUTS=25`. Same fixed evaluation seeds as v5, so ensemble A and B are evaluated on the
  same scenarios.
- Output: `results/crossing_v5_B/`.

```
python scripts/train_all.py --script train_crossing.py --seeds 5 6 7 8 9 --steps 150000 --out results/crossing_v5_B --setup v5
SETUP=v5 CROSSING_DIR=results/crossing_v5_B N_EVAL=50 N_CAL_STATES=40 N_CAL_ROLLOUTS=25 python scripts/evaluate_crossing.py
```

## Roles of the two ensembles

- Ensemble A (seeds 0-4) stays the main result of the paper.
- Ensemble B is reported as a replication **whatever the outcome**, criterion by criterion.
- If a criterion fails for B, the paper says so and the corresponding conclusion is weakened.

## Criteria for "replicated"

All quantities are read from the ensemble rows of `summary.md`.

| Test | Criterion | How it is computed |
|---|---|---|
| 1. Aleatoric along the encounter | Pre-CPA sigma_ale >= 2 x post-passing sigma_ale | Pre-CPA: mean of the test-1 bins -115 ... -5 s. Post-passing: mean of the bins +45 ... +115 s |
| 2. Calibration | Spearman(empirical std, sigma_ale) > 0 (same sign as ensemble A). The p-value is reported but is not part of the criterion | Over all calibration states (`calibration.csv`) |
| 3. Epistemic vs target speed | sigma_epi(10 m/s) >= 1.3 x mean sigma_epi(2, 3, 4, 5 m/s), **and** sigma_ale changes by less than 20 % from 2 to 10 m/s | Clements' sigma_epi (column `epi`) and `ale`, test-3 table |
| 4. Performance | Collision rate with hidden intention (`test_ale`, ensemble) <= 0.10 | Test-4 table |

The value-scale check is applied as in v5 (exclusion above 10x the median of the other members) and
its result is reported.

### How the existing runs score (computed before ensemble B was evaluated)

| Criterion | A, 150k best (main) | A, 375k best | A, 375k final |
|---|---|---|---|
| 1: pre / post ratio | 41.6 / 5.1 = 8.2 -> pass | 39.5 / 25.2 = 1.6 -> fail | 37.6 / 37.0 = 1.0 -> fail |
| 2: Spearman (p) | 0.37 (0.017) -> pass | 0.27 (~0.09) -> pass | 0.28 (~0.08) -> pass |
| 3: epi ratio; ale change | 1.80; -4 % -> pass | 1.55; +45 % -> fail | 1.54; +74 % -> fail |
| 4: collision | 0.04 -> pass | 0.02 -> pass | 0.04 -> pass |

The main result passes all four with a margin. Criteria 1 and 3 separate it from the
long-training results; criterion 2 does not.

### Revision (22 Nov 2026, before ensemble B was evaluated)

The first proposal also required post-passing sigma_ale < 10 (criterion 1) and p < 0.05 (criterion 2).
- Criterion 1: the ratio alone expresses the claim "sigma_ale falls after passing"; the absolute
  threshold added nothing to it.
- Criterion 2: with 40 states, p < 0.05 requires rho > 0.31. If the true correlation were exactly
  ensemble A's 0.37, a new set of 40 states would reach p < 0.05 only about two times in three
  (Fisher z: z(0.37) = 0.39, z(0.31) = 0.32, standard error 1/sqrt(37) = 0.16). The criterion
  would then fail one time in three without anything being wrong with the method.

## Result (22 Nov 2026, evaluated after the criteria were confirmed)

Source: `results/crossing_v5_B/summary.md` and `calibration.csv`. Best checkpoints of seeds 5-9:
150k, 80k, 120k, 130k, 100k (ensemble A: 130k-150k). All members passed the value-scale check
(spreads 36-48).

| Criterion | Ensemble A (seeds 0-4) | Ensemble B (seeds 5-9) | Replicated? |
|---|---|---|---|
| 1: pre / post ratio >= 2 | 41.6 / 5.1 = 8.2 | 49.4 / 6.1 = 8.2 | **yes** |
| 2: Spearman > 0 | 0.37 (p = 0.017) | 0.31 (p = 0.048) | **yes** |
| 3a: epi(10) / mean epi(2-5) >= 1.3 | 1.80 | 1.49 | **yes** |
| 3b: ale change 2 -> 10 m/s < 20 % | -4 % | **-46 %** (44.0 -> 23.8) | **no** |
| 4: collision, hidden intention <= 0.10 | 0.04 | **0.24** | **no** |

Further observations (not criteria):
- Member collision rates on the hidden-intention set: A 0.10 / 0.04 / 0.04 / 0.10 / 0.02;
  B 0.16 / 0.38 / 0.08 / 0.16 / 0.50. The two worst B members (seeds 6 and 9) are the ones whose
  best checkpoint was selected earliest (80k and 100k).
- Ensemble B (0.24) is worse than the median of its members (0.16). Ensemble A (0.04) equals its median.
- In test 3, ensemble B collides more often at low target speeds (0.40 at 2 m/s, 0.08 at 10 m/s),
  and sigma_ale falls with speed along with the collision rate.
- Without a target, ensemble B has sigma_epi 46.5 (A: 13.8) and mean abs e 4.4 m (LOS-PD: 2.9 m).
- Max sigma_epi is lower in collision episodes than in other episodes for B (47.8 vs 57.0); for A it is higher (82.0 vs 61.4).

## Secondary analysis (no extra training)

A K = 10 ensemble of seeds 0-9 (best checkpoints) is evaluated with the same settings. It shows
how much the estimates change with ensemble size. It is not part of the replication criteria.

### Result (22 Nov 2026)

Source: `results/crossing_v5_K10/summary.md` (copies of the best checkpoints of A and B). All ten
members passed the value-scale check (spreads 35-48). K = 10 is not independent of A and B, so it
is not a third replication.

| Quantity (same definitions as the criteria) | A (K = 5) | B (K = 5) | A + B (K = 10) |
|---|---|---|---|
| 1: pre / post ratio | 8.2 | 8.2 | 8.4 (45.9 / 5.4) |
| 2: Spearman (p) | 0.37 (0.017) | 0.31 (0.048) | 0.39 (0.012) |
| 3a: epi ratio | 1.80 | 1.49 | 1.41 |
| 3b: ale change 2 -> 10 m/s | -4 % | -46 % | -10 % |
| 4: collision, hidden intention | 0.04 | 0.24 | 0.06 |

Further observations:
- Test 3 collisions with K = 10: 0 at 2 m/s, 0.12 at 3-5 m/s, 0.04-0.14 at 6-10 m/s. Collisions
  are no longer confined to speeds outside the training range.
- Without a target, sigma_epi is 43.7 (A: 13.8), with best checkpoints from 80k to 150k.
- Max sigma_epi in collision vs other episodes: 65.7 vs 62.6 (almost no difference).
