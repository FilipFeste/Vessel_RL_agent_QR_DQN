# Paper handover: decisions, verified facts and changes (v2 -> v3)

Written 22 Nov 2026 at the end of a Claude Code session in this repository. It records what is
**not** visible from the files alone: decisions taken with Filip, facts checked against code, data
and sources, and the reasons behind the changes to the TMR06 paper. Read this before editing
`paper/tmr06_v3/main.tex`. Several statements in the v2 draft were wrong and have been corrected
on purpose; do not reintroduce them (Section 6).

## 1. Where things are

| What | Path |
|---|---|
| Paper, current version (v3) | `paper/tmr06_v3/main.tex`, `refs.bib`, `figures/`, `scripts/` |
| Paper, previous version (v2, from the Claude Desktop session) | `paper/tmr06_paper_overleaf_v2.zip` |
| Figure 1 script | `paper/tmr06_v3/scripts/fig_decomposition.py` |
| Figures 2-3 script | `paper/tmr06_v3/scripts/fig_results.py` (run from the repo root) |
| Method, theory, reproduction | `docs/method_v5.md` |
| Replication plan, criteria, results | `docs/replication_plan.md` |
| Main ensemble A (seeds 0-4, 150k) | `results/crossing_v5/summary.md`, `calibration.csv`, `performance.csv`, `epistemic_vs_training.md` |
| Longer training (A to 375k) | `results/crossing_v5_long/summary.md` (final models), `eval_best_ckpt/summary.md`, `comparison.md`, `epistemic_vs_training.md` |
| Replication ensemble B (seeds 5-9, 150k) | `results/crossing_v5_B/summary.md` |
| K = 10 (seeds 0-9) | `results/crossing_v5_K10/summary.md` |
| Re-evaluation of A and B with per-bin export (for Fig. 2) | `results/crossing_v5_evalrepro/`, `results/crossing_v5_B_evalrepro/` (`test1_bins.json`) |

Committed on branch `crossing-v5` (2 Dec 2026). `.gitignore` keeps only what is needed to re-run the
evaluations and figures without training: best models and `evaluations.npz` of `crossing_v5`,
`crossing_v5_B` and `crossing_v5_long`, plus the final models of `crossing_v5_long`. Checkpoints
(needed for test 2b / `epistemic_vs_training.py`), `monitor.csv`, older rounds' models and the rotation
GIF are not in git. The K = 10 and re-evaluation folders contain only outputs; to re-run them, copy the
best models of A and B into their `logs/seed*/` folders.

## 2. Decisions taken with Filip in this session

1. **Main result = ensemble A at 150k decisions, best checkpoint.** This was the protocol fixed
   before running (5 seeds x 150k, expectations written down in advance). The 375k run was decided
   afterwards and is reported as a follow-up, not as the main result. Reason: choosing the
   pre-specified analysis guards against picking whichever result looks better. Both are reported.
2. **Longer training (375k) is reported** in one paragraph and in Table 3: performance improves, the
   separation of the two uncertainty types becomes less clear.
3. **Replication with new seeds (B, seeds 5-9)** instead of a rerun with the same seeds, because
   training is deterministic per seed (Section 3). The replication criteria were written down and
   confirmed by Filip **before** B was evaluated (`docs/replication_plan.md`, including a revision
   made before evaluation and its reason).
4. **K = 10 (A + B)** is a pre-planned secondary analysis. It is not an independent replication.
5. **Final criteria** (all from `summary.md` / `calibration.csv`):
   ratio of sigma_ale before CPA (-115...-5 s) to after passing (+45...+115 s) >= 2;
   Spearman(empirical std, sigma_ale) > 0; sigma_epi(10 m/s) >= 1.3 x mean sigma_epi(2-5 m/s);
   sigma_ale change from 2 to 10 m/s < 20 %; collision rate with hidden intention <= 0.10.

## 3. Verified facts (with source)

**Reproducibility.** The 375k run was trained from scratch on 20 Nov. Its weights at 50k, 100k and
150k are bit-identical to the 17 Nov run for all five seeds, and the evaluation curves up to 150k are
identical (checked with `torch.equal` on all state-dict tensors). The evaluation is also
reproducible: re-running `evaluate_crossing.py` for A and B on 22 Nov gave byte-identical
`performance.csv` and `calibration.csv`, and identical test results in `summary.md`. Only the numbers
of the value-scale check differ between runs (e.g. 40.8 vs 47.3 for seed 0), because it uses unseeded
random actions (`action_space.sample()`); no member is near the 10x exclusion threshold in any run.

**Key numbers** (verified against the files in Section 1):

| Quantity | A 150k | B 150k | K = 10 | A 375k final |
|---|---|---|---|---|
| sigma_ale before / after passing | 41.6 / 5.1 = 8.2 | 49.4 / 6.1 = 8.2 | 45.9 / 5.4 = 8.4 | 37.6 / 37.0 = 1.0 |
| Spearman(emp, sigma_ale) (p) | 0.37 (0.017) | 0.31 (0.048) | 0.39 (0.012) | 0.28 (~0.08) |
| sigma_epi(10) / mean(2-5) | 1.80 | 1.49 | 1.41 | 1.54 |
| sigma_ale change 2 -> 10 m/s | -4 % | -46 % | -10 % | +74 % |
| Collision, hidden intention | 0.04 | 0.24 | 0.06 | 0.04 |
| Return, hidden intention | +42.4 | -5.4 | +38.1 | +58.8 |
| sigma_epi without target | 13.8 | 46.5 | 43.7 | 5.5 (best ckpt: 35.6) |

Other verified numbers used in the paper:
- Member collision rates (hidden intention): A 0.10/0.04/0.04/0.10/0.02; B 0.16/0.38/0.08/0.16/0.50.
  Best checkpoints: A 130k-150k; B 150k/80k/120k/130k/100k (worst members = earliest checkpoints).
- CPA rule (hidden intention): collision 0.04, success 0.92, |e| 67.4 m, return -130.1. LOS: 0.84, |e| 3.7,
  return -100.5. At 10 m/s the rule has 0.00 collisions, success 0.90, |e| 70.7 m.
- The rule turns +30 deg (starboard) per decision while 0 < t_CPA < 80 s and d_CPA < 1.5 x 72 m = 108 m
  (`scripts/evaluate_crossing.py:policy_rule`, `HARD_STARBOARD = 4` in v5).
- Test 2b (all members at the same checkpoint, A): sigma_epi without target 14.6 / 13.1 / 11.0 at
  50k / 100k / 150k; on training states 13.0 / 19.1 / 21.9.
- Collision vs other episodes, max over episode (A): sigma_ale 90 vs 73, sigma_epi 82 vs 61, n = 15.
  For B, sigma_epi is lower in collision episodes (47.8 vs 57.0).
- Calibration (A): 17 of 40 states have empirical std 0; 8 of these have t0 > 0.8 t_cross (the
  manoeuvre window has passed). The rest: rho = 0.58, p = 0.004, predicted 48.7 vs empirical 64.6.
- Test 3 (A): mean return 25 at 2 m/s and 112 at 5 m/s; the two epistemic measures differ < 3 %.
- Wilson 95 % intervals in Table 2 were recomputed (0.24 of 50 -> [0.14, 0.37]).
- Fig. 1 values recomputed with its script: (a) 47.8 / 0.8, (b) 2.3 / 22.8.
- Training time: 66 min for five members in parallel on a 4-core / 8-thread laptop (~38-41 decisions/s
  per process). Simulation is ~94 % of the time (10.5 ms per decision vs 2.6 ms per gradient step).

**Sources checked** (full text read in this session):
- Clements et al., arXiv:1905.09638v5: Eq. (4) epistemic = E_i[Var_theta], Eq. (5) aleatoric =
  Var_i[E_theta], Prop. 2.2 total variance, Eq. (7) two-network unbiased estimators; the quantile loss
  corresponds to an asymmetric Laplace likelihood (Eqs. 2-3); the auxiliary networks are "both trained on
  the targets used in QR-DQN"; randomized MAP sampling (Pearce et al.).
- Hoel et al. (EQN), arXiv:2105.10266v2: aleatoric Var_tau[E_k Z], epistemic Var_k[E_tau Z] (Eq. 17),
  RPF prior (Eq. 14), own replay buffer per member with p_add. Epistemic test: maximum speed of other
  vehicles from 15 m/s (training range 10-15) to 25 m/s; "the ego vehicle starts in the non-occluded
  region close to the intersection"; other vehicles' speeds are in the state (Eq. 18).
- Lockwood & Si, arXiv:2208.09052: Table 1 ("A Selection of Works") has 14 rows: 10 epistemic only, 1
  aleatoric only, 3 both (Moerland 2017, Clements 2019, Mai et al. 2022).
- Hullermeier & Waegeman, arXiv:1910.09457v3, Sec. 2.3 "Reducible versus irreducible uncertainty":
  context-dependence of the split. Journal section numbering not checked.

## 4. Conceptual points settled in this session

- **Eq. (5) and the EQN measure.** Eq. (5) is Clements' definition. It splits exactly into
  Var_k(mu_k) (EQN measure, disagreement about the expected value) plus the mean over i of
  Var_k(theta_ki - mu_k) (disagreement about the shape). The cross term is zero because each member's
  deviations sum to zero. This is the new Eq. (10) in v3. sigma_ale (Eq. 4) is unaffected by pure
  offsets between members, but is inflated by members with a wider spread.
- **Members are not fitted to the same targets.** Each member bootstraps from its own target network
  and greedy policy on its own data, so members with different near-optimal manoeuvres need not agree
  on frequent states. This is a likely cause of the high sigma_epi baseline.
- **RPF** (random prior functions) makes members disagree where there is no data, so sigma_epi is not
  underestimated there. It does **not** lower the baseline on training states.
- **Mixing checkpoints inflates sigma_epi.** Members from different training lengths disagree (A 375k
  best: 35.6 vs 5.5 with final models; B: 46.5 without a target).
- **Penalty size.** Two separate effects: (i) tail resolution, lowest quantile level 1/64; (ii) for
  |u| > kappa = 1 the quantile Huber gradient carries only the sign, and Adam normalizes, so the size
  of a large rare error hardly enters the updates. Penalties -50/-200/-500 gave bit-identical networks
  (`docs/method_v5.md` 10.3), also in states just before a collision where its probability >> 1.6 %,
  so this is (ii), not (i). Huber is the *more* magnitude-sensitive part (quadratic near zero); the
  sign-only behaviour comes from the quantile loss itself.
- **Truncation** is handled correctly (sb3 2.9.2 bootstraps on `TimeLimit.truncated`). The rise of
  sigma_epi after passing is more likely caused by the observation: the receding target's relative
  position keeps growing until 1500 m, and the largest distances occur only at the end of episodes.
- **Test 3 interpretation.** Training speeds are U[2, 5], so the rise of sigma_epi inside 2-5 m/s is
  not explained by fewer data at 5 m/s. Untested hypotheses: value level grows with speed; faster
  target -> shorter encounter -> fewer states per episode; episode averaging includes post-passing part.
- **Calibration test** measures (a) level (predicted / empirical = 1.3) and (b) ranking (Spearman).
  With 40 states, p < 0.05 needs rho > 0.31; at a true rho of 0.37 a new sample reaches p < 0.05 only
  about two times in three.

## 5. Changes from paper- v2 to v3

Abstract: epistemic estimate "increases with target speed and is highest outside the training range";
replication (24 % vs 4 %) and longer training mentioned; limitations rephrased.
Introduction: why QR-DQN despite Larsen et al.; Lockwood & Si phrased as "fourteen works in the summary
table"; contributions include replication and longer training.
Sec. 2.2: Eq. (2) with (1 - d) and truncation; Eq. (3) with tau_i, kappa = 1, sum over i / mean over j;
sentence on sign-only gradient for |u| > kappa.
Sec. 2.3: asymmetric Laplace likelihood; "why the two terms behave differently" rewritten (no convergence
guarantee; members bootstrap from their own targets).
Sec. 3.1: "trained on the QR-DQN targets". Sec. 3.2: new Eq. (10) (split of sigma_epi); EQN test
description corrected (ego vehicle starts non-occluded; 15 -> 25 m/s).
Sec. 4.4: hyperparameters, checkpoint selection (10 episodes every 10k; members 130k-150k), training
time; test 2b; uncertainty in collision episodes; CPA rule defined; pointer to follow-ups.
Sec. 5.2: rule in text and Table 2 (with |e| and replication row); collision-episode sentence.
Sec. 5.3: explanation of the sigma_epi rise after passing; calibration "decided" states explained.
Sec. 5.4: "responds mainly to its own source"; epi ~ EQN interpreted via Eq. (10); hypotheses for the
in-range rise; test 2b paragraph.
New Sec. 5.5 "Robustness: new seeds and longer training" with Table 3.
Sec. 5.6 Limitations: penalty paragraph split into (i)/(ii); ensemble paragraph corrected (RPF);
new "training and selection" paragraph; "not fully converged" sentence removed.
Conclusions and future work updated. Figures 2 and 3 replaced by `fig_encounter.pdf` and
`fig_speed.pdf` (no titles inside the figure, shared y-axis from 0, main solid with +-1 SD band,
replication dashed, consistent names).

## 6. Do not reintroduce (errors corrected on purpose)

- "The members are fitted to the same targets" (wrong for seed ensembles and EQN).
- "Random prior networks and bootstrapping would address" the high epistemic baseline.
- Linking the identical networks for -50/-200/-500 to the 1.6 % tail resolution.
- "Each estimate responds to its own source and not to the other" as a general claim (fails for B).
- "Collisions occur only outside the training range" as a general claim (true for A only).
- "Grows with the distance from the bulk of the training data" (training speeds are uniform).
- "Starts the episodes where nothing is occluded" (EQN: only the ego vehicle starts non-occluded).
- The 4 % collision rate presented as the method's performance without the replication.

Figures 2 and 3 are made by `paper/tmr06_v3/scripts/fig_results.py` from the re-evaluation outputs
(Section 1). Colour = measure (sigma_epi blue, EQN orange, sigma_ale green), line style = ensemble
(solid main, dashed replication), dotted = no-target reference or LOS. Both panels of each figure share
a y-axis from 0. The band in Fig. 2 is +-1 SD over the decisions in each 10 s bin (spread between
states, not a confidence interval). A check of `main.tex` without compiling: all 19 references and
24 citations resolve, and environments are balanced.

## 7. Still open

- Page count not checked (no LaTeX here). v3 is about 0.5-0.75 page longer than v2. If it exceeds
  6 pages, candidates to shorten: the preliminary-study paragraph, Table 1.
- Remaining `\todo` items for Filip: e-mail, supervisor/acknowledgements, why not the 6DOF model, side of
  avoidance (crossing from starboard makes own ship the give-way vessel), novelty claim vs the project
  thesis literature review.
- The template: `main.tex` says "same template as the style example", which was not available in this
  session.
- Commit of code, docs and results (`summary.md`, figures, csv; not `logs/`) is pending Filip's approval.
