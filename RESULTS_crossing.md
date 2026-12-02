# Crossing experiment: results and discussion (rounds 2 and 3, 16 Nov 2026)

Round 3 is reported first; the round-2 sections below are kept, with the reward diagnosis corrected
(see "Why the agent does not avoid"). Numbers from `results/crossing_r3_p200/summary.md`,
`results/crossing_r3_p500/summary.md`, `results/crossing_round2/summary.md` and the diagnostics
`results/diagnose_penalty_r2r3.md`, `results/diagnose_penalty_scale01.md`. Design in
`docs/design_crossing.md`. Working material, not paper text.

## Round 3: larger collision penalty (-200 and -500) has no effect

Filip asked for a third round with a larger collision penalty. Two full runs (5 seeds, 300k steps)
were made, with -200 and -500; everything else as in round 2 (-50).

**Result: the penalty never reached what the network learned.**
- Training was bit-identical: for every seed, episode lengths, outcomes and minimum distances in
  `monitor.csv` are identical for -50, -200 and -500 (seed 1 of round 2 differs slightly from round 3,
  -200 and -500 are identical for all seeds). The final network weights for -200 and -500 are equal
  (max parameter difference 0.0).
- The networks predict Q = +65 to +73 one second before a collision, for all 15 final models. The
  actual return from that state is -50, -200 or -500. The agent has not learned that a collision is bad.
- Evaluation (best checkpoints, 20 episodes per set) therefore repeats round 2: collision 0.70-0.75
  on the hidden-intention set (target-blind LOS-PID 0.80), mean |e| 1.6-1.9 m without target, test 1
  shows the same rise of sigma_ale before CPA (0.47 -> 0.90 at -5 s, 0.28 without target), test 2
  fails (Spearman -0.53 / -0.40), test 3 is flat. Small differences between the -200 and -500 tables
  come only from EvalCallback picking different checkpoints (eval returns are scored with the penalty).

| run | train collision (last 100k) | test collision (30 ep., final models) | Q 1 s before collision | actual return |
|---|---|---|---|---|
| round 2, -50 | 0.64-0.67 | 0.80 | 65-73 | -50 |
| round 3, -200 | 0.64-0.67 | 0.80 | 65-73 | -200 |
| round 3, -500 | 0.64-0.67 | 0.80 | 65-73 | -500 |
| diagnostic, reward x 0.1, -200 | 0.65-0.67 | 0.77-0.83 | -24 to 13 | -200 |
| diagnostic, reward x 0.1, -500 | 0.65-0.67 | 0.77-0.83 | -24 to 13 | -500 |

### Why the size of the penalty does not matter (mechanism)

QR-DQN is trained with the quantile Huber loss (kappa = 1). When a predicted quantile is more than 1
away from its target, the gradient of that term depends only on the *sign* of the error and on tau,
not on its size. A predicted +70 against a target of -50 or -500 gives exactly the same gradient. Adam
then normalises gradient magnitudes as well. As long as the collision quantiles stay far from the
collision value, which they did for the entire training, -50, -200 and -500 produce identical updates.
In plain words: quantile regression is robust to outliers, and to this network a collision is a rare
outlier. What would move the estimate is how *often* collisions follow a state, not how large the
penalty is; and with one terminal collision transition per encounter (under 1 % of the replay buffer),
the network never separated pre-collision states from safe ones in 300k steps.

A diagnostic with the whole reward scaled by 0.1 (does not change the optimal policy; flag
`--reward-scale` in `scripts/train_crossing.py`, 2 seeds per penalty) tested whether the reward scale
was the bottleneck. It was not: learning changed (training diverges from round 2 after 2.6k steps)
and the pre-collision Q moved somewhat towards the truth, but -200 and -500 again gave identical
agents, the collision rate stayed at 0.65 in training and about 0.8 in test, and path following got
worse (mean |e| 7-8 m). Not a candidate design.

### Consequence for the round-2 diagnosis

Round 2 concluded that "the agent has found the better option under this reward" (colliding scores
higher than the crude avoidance rule). The re-scoring table is correct arithmetic, but it was not the
cause: the agents do not know the value of colliding at all, so they could not have weighed it. The
real cause is that the sparse terminal penalty is not learned.

### Options for a round 4 (decision for Filip; none started)

1. **Reserve plan now.** Paper on the pilot, with the crossing setup as the second part: test 1
   (sigma_ale rises before CPA and falls after) is a positive response to an observable risk source,
   and the failure to learn avoidance is explained by the mechanism above. Lowest risk for 25 Nov.
2. **Dense instead of sparse penalty.** Make the proximity penalty (today -0.2 (216 - d)/72 per step,
   at most -0.6) the main signal, e.g. 10x larger, so that every step close to the target carries a
   cost. Frequent signals are what quantile regression learns. One run of 5 seeds is about 40 min.
   Changes the reward design; must be justified in the paper.
3. **Longer training (e.g. 1M steps).** Cheapest to explain, but nothing indicates that collision
   learning is under way (training collision rate is flat at 0.65 from 50k to 300k steps).

Recommendation (before round 4): start option 2 once (Tuesday), and fall back to option 1 on Friday 20 Nov if it does
not reduce the collision rate clearly below the target-blind baseline.

### Round 4, quick test of option 2 (Filip's choice): proximity coefficient 0.2 -> 2.0

3 seeds, 100k steps (9.5 min), collision -200, everything else unchanged
(`results/crossing_r4_quick_prox2/`, `--prox-coef 2.0`).

| seed | train collision, 75-100k | test collision (30 ep., final) | mean abs e [m] | Q 1 s before collision | actual return |
|---|---|---|---|---|---|
| 0 | 0.62 | 0.80 | 7.2 | -64 | -204 |
| 1 | 0.61 | 0.77 | 10.8 | -86 | -204 |
| 2 | 0.60 | 0.73 | 15.0 | -92 | -204 |

- **The value function now registers the danger**: Q before a collision is -64 to -92, against +65 to +73
  in rounds 2-3. The dense penalty is learned, as the mechanism predicted.
- **The policy does not avoid yet**: collision rate in training 0.60-0.62 at the end (round 2: 0.65),
  in test 0.73-0.80 (LOS-PID 0.80). Path following is worse than before (mean |e| 7-15 m vs 2 m), as
  expected early in training with a larger penalty scale.
- Scripted policies under the new reward (hidden-intention set, 20 episodes): LOS-PID -185, CPA rule
  with margin 1.5 R_SAFE -183, with margin 2.5 R_SAFE -152. Safe passes inside 216 m are now costly,
  so the reward favours early, wide avoidance; a crude late turn is not better than colliding.

### Setup v2, quick test (3 seeds, 100k steps, `results/crossing_v2_quick/`)

| seed | train collision, 75-100k | test collision (30 ep.) | mean abs e [m] | Q 1 s before collision | actual return |
|---|---|---|---|---|---|
| 0 | 0.67 | 0.77 | 7.1 | -6 | -201 |
| 1 | 0.70 | 0.73 | 7.6 | -16 | -201 |
| 2 | 0.63 | 0.77 | 5.8 | 2 | -201 |

No avoidance yet. Diagnostic at the middle of the encounter (target at 4 m/s, fixed intention, target
about 300 m away, 8 episodes, seed 0): the network predicts Q = +10 to +21 for *every* action (difference
between "keep going" and "hard starboard" 0.0-0.2). The true discounted return from that state is -120 to
-143 if the agent continues (it always collides) and -20 to -40 if the scripted rule takes over (it always
avoids). So avoiding is worth about 100 more, and the network sees neither the danger nor the difference
between actions. Training curve: collision 0.32 in the first 25k steps (random exploration, but then half
the episodes leave the corridor), then 0.6-0.7 once the policy becomes greedy.

Interpretation: the critic has never seen enough transitions in which a sustained turn avoids the target.
Epsilon-greedy exploration perturbs single steps; avoidance needs ~20-40 s of consistent turning. This is
the same mechanism Larsen et al. (2021) give for off-policy agents failing once obstacles appear: the
replay buffer hardly ever contains the informative transitions.

### Setups v3 and v4 (heading-offset action with autopilot), quick tests

Design and motivation in `docs/design_crossing.md`. 3 seeds, 40k decisions of 5 s each (about 1000
episodes per seed). Test: 30 hidden-intention episodes, the same for every policy; the baseline
(offset 0 / no change = LOS-PD) collides in 0.60 of *these* episodes.

| setup | checkpoint | test collision (seeds 0/1/2) | mean abs e without target [m] | Q one decision before collision |
|---|---|---|---|---|
| v3 (absolute offset) | final | 0.60 / 0.70 / 0.63 | 2.8-3.1 | -86 to -97 |
| v4 (offset change, held) | best | 0.73 / 0.60 / 0.67 | 2.8-6.6 | |
| v4 | final | 0.77 / 0.63 / 0.63 | 2.8-3.7 | -48 to -84 |

Neither learned avoidance. In both, the networks mostly choose "offset 0 / no change"; seed 0 of v4
alternates -15/+15 deg (zigzag around the path, also without target). Mid-encounter (target 350-400 m
away, v4 final seed 0) Q is -17 to +3 for all actions, while the true discounted return of continuing
is about -160: the danger is learned only in the last decisions before contact and has not
propagated back to the point where turning still helps.

Data budget: 40k decisions is about 1000 episodes. COLREGS_gym trains 200k decisions (5 s each) with
PPO and 6 parallel environments, on a narrower scenario. Our quick tests may simply be too short to
show the effect; a longer run would tell.

Note on wall-clock time: the PC went to sleep during both runs (v3 34 min, v4 47 min for about 14 min
of CPU time). Sleep must be disabled for longer runs.

### Setup v5 (v4 + CPA/TCPA features), semi-long test: avoidance is learned

3 seeds, 100k decisions of 5 s (45 min with the PC kept awake), `results/crossing_v5_semi/`. Evaluation
on the same 50 hidden-intention episodes for every policy (deterministic):

| policy | collision | left corridor | success | return | mean abs e [m] | mean min dist [m] |
|---|---|---|---|---|---|---|
| baseline (LOS-PD) | 0.72 | 0.00 | 0.28 | -68.8 | 3.3 | 76 |
| CPA rule (+30 deg/decision when d_CPA < 1.5 R_SAFE within 80 s, then back) | 0.06 | 0.06 | 0.88 | -130.7 | 69.6 | |
| seed 0, best (= final, 100k) | 0.10 | 0.12 | 0.78 | **+29.8** | 16.3 | 121 |
| seed 1, best (90k) | 0.24 | 0.32 | 0.44 | -67.8 | 39.7 | 146 |
| seed 2, best (= final, 100k) | 0.08 | 0.08 | 0.84 | -20.7 | 38.0 | 131 |

Without target all three keep |e| at 3.5-4.1 m and succeed in every episode (baseline 2.8 m).

- **First time in the project that the agent learns to avoid.** Collision drops from 0.72 to
  0.08-0.24, and seed 0 has a clearly higher return than both the baseline and the CPA rule, i.e. it
  avoids with smaller deviations than the scripted rule.
- Training curves: collision 0.6 until about 60k decisions, then falls to 0.14-0.22 in the last 20k.
  Best checkpoints are at 90-100k, so learning was still under way when training stopped.
- Weak point: the agents sometimes do not steer back and leave the 200 m corridor (8-32 %); seed 1
  most. Longer training should reduce this (leaving the corridor costs the rest of the path reward).
- Q one decision before a collision: -278 / -58 / -235 (true about -205): two seeds have learned
  the size of the collision cost.

Next: full run, 5 seeds, 150k decisions, then the full evaluation (tests 1-4, 3b).

#### v5 semi-long: uncertainty (3 members, preliminary; `results/crossing_v5_semi/summary.md`)

Value-scale check: all three members pass (mean quantile spread 57-61). Ensemble on the hidden-intention
set (15 episodes): collision 0.07 (LOS-PD 0.80, CPA rule 0.07), return -2.9 (CPA rule -118).

**Test 1 (sigma_ale along the encounter): as expected, and much clearer than in v1.** The target is
visible and approaching from t = 0 (TCPA about 120 s at the start), so the encounter begins at once:

| t - t_CPA [s] | -115 | -85 | -55 | -25 | -5 | +5 | +15 | +35 | +65 | no target |
|---|---|---|---|---|---|---|---|---|---|---|
| sigma_ale | 58 | 53 | 41 | 37 | 33 | 26 | 15 | 7.6 | 6.8 | 5.2 |
| sigma_epi | 28 | 33 | 22 | 20 | 15 | 13 | 7.9 | 6.1 | 6.0 | 14 |

sigma_ale is 5-10x higher during the approach than after passing and without target. It is highest
early, when the intention (manoeuvre at 30-80 % of the crossing time) is still open and the agent has not
yet committed to its avoidance, and falls as the situation resolves. v1: 0.46 -> 0.83 -> 0.26.

**Test 2 (calibration): now positive.** 15 states x 20 rollouts with a fresh intention: empirical std of
the return mean 30 (0-111), predicted sigma_ale mean 48; Spearman 0.51. Same order of magnitude
(over-estimate about 1.6x) and correct ranking. v1: prediction 15x too small, Spearman -0.52.

**Test 3 (sigma_epi vs target speed, intention fixed): rises beyond the training range.**

| speed [m/s] | 2 | 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|
| sigma_epi | 16.4 | 15.7 | 18.2 | 18.6 | 25.0 | 28.4 | 29.5 |
| sigma_ale | 26.5 | 27.5 | 38.4 | 32.0 | 38.1 | 47.0 | 51.8 |
| mean abs e [m] | 37 | 35 | 12 | 13 | 38 | 61 | 79 |

Inside the training range (2-5 m/s) 16-19, outside 25-30 (+60 %). Caveats: sigma_ale rises too,
although with a fixed intention the true outcome spread is near zero; aleatoric estimates are not
reliable out of distribution, which the paper should state. epi is still mostly a Q-level difference
between members (epi_q 14.8-28.2), but now it varies with the situation instead of being a constant
offset. The agents make very large detours for fast targets (|e| 61-79 m) and do not collide.

**Test 3b (sigma_epi vs training steps): not as expected with two checkpoints.** Training states: 7.5
(50k) -> 10.5 (100k); 10 m/s states: 18.7 -> 30.6; no target: 7.9 -> 6.4. The out-of-distribution /
in-distribution ratio grows (2.5 -> 2.9), but in-distribution epi does not fall: between 50k and 100k
the agents change from path following to avoidance and learn collision values of -200, so the members
are in different phases. The full run (checkpoints 50/100/150k) will show whether it falls later.

**Uncertainty vs collisions:** no difference in max sigma per episode (only 7 collisions).

### Setup v5, full run: 5 seeds x 150k decisions (`results/crossing_v5/`)

Method and reproduction: `docs/method_v5.md`. All five members pass the value-scale check (spread 26-37).
20 episodes per set, the same scenarios for every policy.

**Test 4 (performance), hidden-intention set:**

| policy | collision | success | return | mean abs e [m] | mean min dist [m] |
|---|---|---|---|---|---|
| LOS-PD baseline | 0.85 | 0.15 | -105.8 | 4.0 | 75 |
| CPA rule | 0.10 | 0.90 | -134.5 | 65.8 | 116 |
| **QR-DQN ensemble** | **0.05** | 0.90 | **+35.7** | 18.0 | 112 |
| members 0-4 | 0.05-0.10 | 0.85-0.90 | -37 to +41 | 15-39 | 106-136 |

Without target: ensemble |e| 2.8 m, return 211 (baseline 209). The ensemble avoids as well as the rule
with a much smaller detour.

**Test 1 (sigma_ale along the encounter): as expected.** sigma_ale 53 at -115 s, 33-39 in the last 45 s
before CPA, 21 at +15 s, 5-6 from +45 s on; no-target reference 2.1. sigma_epi does *not* follow the
encounter: 21-33 throughout, rising again late in the episode (to 41 at +115 s), no-target 13.8.

**Test 2 (calibration): partly.** 25 x 25 rollouts. Empirical std mean 36 (0-106), predicted sigma_ale
mean 50 (same order, about 1.4x too large); Spearman 0.36 (semi-long run with 3 members: 0.51).

**Test 3 (sigma_epi vs target speed): as expected, monotone.**

| speed [m/s] | 2 | 3 | 4 | 5 | 6 | 8 | 10 |
|---|---|---|---|---|---|---|---|
| sigma_epi | 27.4 | 28.7 | 31.3 | 35.2 | 39.8 | 49.4 | 55.2 |
| sigma_ale | 26.1 | 25.0 | 23.8 | 23.7 | 21.4 | 24.3 | 26.0 |
| collision | 0 | 0 | 0 | 0 | 0 | 0.10 | 0.15 |

sigma_epi rises steadily with speed and is 1.4-1.6x the in-range level at 8-10 m/s, where the first
collisions occur; sigma_ale stays flat (as it should with a fixed intention). Caveat: sigma_epi already
rises inside the training range (27 -> 35 from 2 to 5 m/s), so the effect is a trend with speed rather
than a jump at the training boundary.

**Test 3b (sigma_epi vs training steps): not as expected for training states.**

| checkpoint | train | no target | 10 m/s |
|---|---|---|---|
| 50k | 13.0 | 14.6 | 14.8 |
| 100k | 19.1 | 13.1 | 40.9 |
| 150k | 21.9 | 11.0 | 51.4 |

Disagreement falls where the task is stable (no target: 14.6 -> 11.0) and grows strongly out of
distribution (10 m/s: 14.8 -> 51.4), so the OOD/in-distribution contrast sharpens with training (1.1 ->
2.3). On training states with a target it rises, because the members learn avoidance (from about 60k)
in different ways and the value scale changes; 150k decisions is not enough for them to converge.

**Uncertainty vs collisions:** maximum per episode is higher in collision episodes (ale 97 vs 73,
epi 90 vs 61), but n = 6 collisions.

#### v5 full run, re-evaluated with 50 episodes per set and 40 calibration states (final numbers)

The 20-episode evaluation is kept in `results/crossing_v5/eval_n20/`; `results/crossing_v5/summary.md`
and `figures/` now hold the 50-episode evaluation. Value-scale check: all pass (31-43).

| set | policy | collision | success | return | mean abs e [m] |
|---|---|---|---|---|---|
| test_ale | LOS-PD | 0.84 | 0.16 | -100.5 | 3.7 |
| test_ale | CPA rule | 0.04 | 0.92 | -130.1 | 67.4 |
| test_ale | **ensemble** | **0.04** | 0.88 | **+42.4** | 17.4 |
| test_ale | members | 0.02-0.10 | 0.86-0.92 | -32 to +52 | 16-36 |
| train | ensemble (LOS-PD) | 0.06 (0.66) | 0.86 | 75.0 (-33.9) | 14.6 |
| no target | ensemble (LOS-PD) | 0 (0) | 1.00 | 212.0 (208.6) | 2.8 (2.9) |

- Test 1: sigma_ale 55 (-115 s) -> 31-37 (last 35 s before CPA) -> 19 (+15 s) -> 4.7-5.8 (from +45 s);
  no target 2.1. Unchanged from the 20-episode run.
- Test 2: 40 states x 25 rollouts. Empirical std mean 37 (0-108), predicted sigma_ale mean 48 (1.3x);
  Spearman 0.37, p = 0.017 (significant at 5 %). 17 of 40 states have empirical std below 1 (outcome
  already decided), which limits the rank correlation.
- Test 3: sigma_epi 27.9 / 28.7 / 31.3 / 35.2 (2-5 m/s) -> 40.0 / 48.7 / 55.3 (6 / 8 / 10 m/s);
  sigma_ale 22-27 flat. Collisions appear only out of distribution (0.02 / 0.12 / 0.12 at 6 / 8 / 10 m/s).
- Uncertainty vs collisions (n = 15 collision vs 385 other episodes): mean of the per-episode maximum
  ale 90 vs 73, epi 82 vs 61. Higher in collision episodes, not tested for significance (per-episode
  values are not stored).

---

# Round 2 (archived in `results/crossing_round2/`)

## Status in one paragraph

The agents learned path following but **not collision avoidance**. Their collision rate equals that of
the target-blind LOS-PID baseline (0.75 vs 0.80 with hidden intention). The diagnosis is the reward, not
the learning: under the current constants, colliding gives a *higher* return than avoiding. Of the
uncertainty tests, only test 1 behaves as expected. Calibration (test 2) and the epistemic lever (test 3)
fail, and both failures follow from the agent not having learned the collision consequences. A third
round needs a larger collision penalty, which is a design decision for Filip.

## Training

Five seeds, 300k steps, five in parallel (36 min). Eval returns are noisy (10 eval episodes, collisions
worth -50 each) and the best checkpoints come from 110k-270k steps. All five members pass the value-scale
check (mean quantile spread 2.1-7.0; no member more than 10x the median of the others).

## Test 4: performance (20 episodes per set)

| set | LOS-PID collision | CPA rule collision | ensemble collision | ensemble mean abs e [m] | CPA rule mean abs e [m] |
|---|---|---|---|---|---|
| no target | 0.00 | 0.00 | 0.00 | 1.4 | 5.1 |
| hidden intention (test_ale) | 0.80 | 0.00 | 0.75 | 2.0 | 34.7 |
| fixed intention, 2-5 m/s | 0.85-1.00 | 0.00-0.05 | 1.00 | 1.6-2.2 | 34-47 |
| fixed intention, 6-10 m/s | 0.65-0.95 | 0.00 | 0.75-1.00 | 2.1-2.7 | 21-34 |

The ensemble's mean minimum distance (67-80 m) equals the baseline's: it does not deviate from the path
for the target. The "CPA rule" is LOS-PID plus hard starboard when the predicted closest point of approach
is inside 1.5 safety radii within 80 s; it shows that avoidance is feasible.

### Why the agent does not avoid (round-2 analysis; corrected in round 3 above)

Episode returns on the hidden-intention set: LOS-PID (collides 80 %) 19.1, ensemble (75 %) 62.0, CPA rule
(0 %) **-25.0**. The rule avoids every collision and still scores lowest, because a detour of 30-50 m costs
more path reward than the -50 penalty. The agent has found the better of the two under this reward.

Re-scoring the same episodes with a different collision penalty P (return + (P + 50) x collision rate):

| P | LOS-PID | ensemble | CPA rule |
|---|---|---|---|
| -50 (current) | 19 | 62 | -25 |
| -100 | -21 | 25 | -25 |
| -200 | -101 | -51 | -25 |

The break-even is near P = -100; at P = -200 even the crude rule beats colliding by a clear margin.
(This ignores that the agent would also adapt; it is a lower bound on the incentive.)

## Test 1: aleatoric uncertainty along the encounter (as expected)

sigma_ale against time to the closest point of approach (hidden intention set), with the no-target
reference at 0.26:

| t - t_CPA [s] | -115 | -65 | -35 | -15 | -5 | +5 | +25 | +55 |
|---|---|---|---|---|---|---|---|---|
| sigma_ale | 0.46 | 0.49 | 0.67 | 0.83 | 0.81 | 0.66 | 0.52 | 0.48 |

The predicted pattern appears: low far from the encounter, a peak in the last 30 s before CPA, a fall
after passing, and lowest without a target. This is the first response to a lever in the project and
supports the observability argument from the pilot. Caveat: it may reflect the outcome (collision or
not) becoming imminent rather than the hidden intention; test 2 is needed to tell them apart.

## Test 2: calibration (fails)

24 states x 25 rollouts with a fresh intention conditioned on the history. Empirical std of the discounted
return: mean 10.0 (0-26). Predicted sigma_ale: mean 0.64. The prediction is 15x too small, and the rank
correlation is negative (-0.52). The empirical spread is dominated by "collision or not", a -50 jump. The
quantile network does not represent that bimodality, consistent with an agent that has not learned how
collisions depend on the target's behaviour.

## Test 3: epistemic vs target speed (no response)

sigma_epi stays at 8.7-9.8 for speeds 2-10 m/s, with no trend beyond the 5 m/s training limit. Two
observations explain why it is uninformative:
- `epi` and `epi_q` are equal to three decimals, so the disagreement is almost entirely an offset in the
  members' Q-levels, not a difference in the shape of the return distributions.
- That offset is largest without a target (12.6) and grows after the encounter (9 -> 16). Members disagree
  about the value of path following itself, probably because their best checkpoints come from different
  training stages (110k-270k steps). This is a baseline level that would mask any speed effect.

## Uncertainty and collisions

Maximum sigma_ale per episode: 0.90 in collision episodes vs 0.91 without (n = 147 vs 13). No signal,
expected since the agent does not act on the risk.

## Recommendation for round 3 (as written after round 2; superseded)

1. **Collision penalty -200** (break-even analysis above), all else unchanged. This is the only change that
   addresses the diagnosed cause. Expected cost: 36 min training.
2. Optional: evaluate members from the same training step (e.g. final model, or best within the last
   100k steps) to reduce the Q-offset in the epistemic estimate.
3. If round 3 has not produced avoidance by **Friday 20 Nov**, the reserve plan applies: paper on the pilot,
   with the crossing setup and test 1 as the motivating outlook.
