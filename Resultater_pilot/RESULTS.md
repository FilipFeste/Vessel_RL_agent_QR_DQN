# Results and discussion

Session of 16 Nov 2026. Numbers are from `results/summary.md` (auto-generated) and the figures in
`results/figures/`. This is working material for the TMR06 report, not report text.

## 1. Simulator checks (phase 1)

See `docs/mcsimpy_findings.md`. Short version:

- The suspected current bug is **open-loop directional instability** of the Gunnerus 3DOF
  parameters (net linear yaw damping +0.65e6 at 5 m/s, i.e. negative damping). `Crb @ nu` vs
  `Crb @ nu_r` changes the steady yaw moment under 0.3 m/s side current by 9 Nm. With a heading
  controller the current effect is clean, so current is a valid experimental lever. Decision:
  document, do not modify mcsimpy.
- `eta_dot` uses the stored `self._nu` inside the RK4 stages (finding 2); negligible here.
- 5 700 RK4 steps/s on one core; Fx = 50 kN gives the 5.15 m/s reference speed.

## 2. Environment and baseline (phases 2-4)

- A first yaw-moment limit of 4e5 Nm made the task infeasible: the Munk moment of the added mass
  (-(Ma22 - Ma11) u v ~ 5.3e5 v Nm) exceeds the control authority as soon as |v| > 0.75 m/s. Both
  the baseline and random exploration ended in divergence. With M_MAX = 1.5e6 Nm (one-ship-length
  turning radius) the task is well posed. Worth stating in the report: the generalised-force
  interface of mcsimpy hides what a realistic rudder authority is, and the hull's instability makes
  the choice decisive.
- LOS (Delta = 60 m) + PD (Kp = 4e6, Kd = 1e7), 1 s hold, quantised to the agent's seven levels:
  100 % success on all four test cells, mean |e| 5.3-5.9 m, return 121-130. The gains come from a
  small sweep; no integral action (ILOS) is used, so a steady-state offset under current remains.

## 3. Training (phase 5)

Five seeds, 150k steps each (11 min per seed on CPU, three in parallel). All seeds pass the baseline
after ~30k steps and reach eval returns of 190-200 by 120k steps (`results/figures/learning_curves.png`).

**Seed 0 diverged late**: eval return fell from 171 (120k) to -22 (140k) and -1 (150k); its final
network has a quantile spread of 81 return units and Q ~ 97, against 0.2-0.3 and Q ~ 66 for the four
healthy seeds. This is the familiar late-training instability of DQN-style methods when the final
model, not the best checkpoint, is kept. Seeds 1-4 are used for the ensemble below; the evaluation
with seed 0 included is archived in `results/ensemble_k3_incl_seed0/` (seeds 0-2) and discussed in 4.4.
The exclusion criterion is explicit and checkable: eval collapse plus a quantile std more than ten
times the median of the other members.

## 4. Test matrix (phases 6-7), ensemble of seeds 1-4, 20 episodes per cell

| cell | success | return | mean abs e [m] | baseline mean abs e | aleatoric std | epistemic std |
|---|---|---|---|---|---|---|
| port, sigma 0.0 (in-dist) | 1.00 | 203.5 | 1.4 | 5.4 | 0.201 | 0.723 |
| port, sigma 0.2 (aleatoric lever) | 1.00 | 201.0 | 1.5 | 5.3 | 0.200 | 0.710 |
| starboard, sigma 0.0 (epistemic lever) | 1.00 | 177.3 | 2.6 | 5.4 | 0.216 | 0.676 |
| starboard, sigma 0.2 (both) | 1.00 | 179.3 | 2.6 | 5.9 | 0.219 | 0.678 |

Sigma sweep (port side): aleatoric std 0.202, 0.204, 0.203, 0.207, 0.217 for sigma = 0, 0.1, 0.2, 0.3, 0.4;
epistemic std 0.74-0.69 with no trend; mean |e| 1.8 -> 2.3 m. Spearman correlation with |e| over all
18 900 test steps: aleatoric +0.50, epistemic -0.15.

### 4.1 Control performance

The agent beats the LOS-PID baseline on tracking error by a factor of ~3.7 in distribution (1.4 vs
5.4 m) and ~2 on the held-out current side (2.6 vs 5.4 m), with 100 % success everywhere and lower
return variance across episodes. Each single seed also beats the baseline in every cell. The agent
crabs into the current from the start (it uses the course-error observation), while the PD baseline
without integral action carries a steady offset. This comparison is fair on actuator terms (same hold,
same quantised moment) but the baseline is deliberately simple; an ILOS or PID with integral term would
narrow the gap and should be reported as a limitation.

Generalisation to the held-out side is imperfect: mean |e| nearly doubles (1.4 -> 2.6 m) and the
return drops by 13 %. The network has therefore not learned the port/starboard mirror symmetry
exactly, which is what makes the held-out side a genuine, if mild, distribution shift. One seed
(seed 4) generalises almost perfectly (1.7 m), the others degrade to 2.7-3.4 m.

### 4.2 Aleatoric lever: essentially no response (negative result, explainable)

The aleatoric std does not move between sigma = 0 and 0.2 (0.201 vs 0.200) and rises only 7 % at
sigma = 0.4, outside the training range. The estimate is tiny in absolute terms: 0.2 on Q ~ 67,
i.e. the ensemble-mean return distribution is almost a point mass. That is actually correct: the
return is nearly deterministic in this task. With |e| kept below 2 m the reward factor exp(-|e|/20)
is above 0.9, so a current fluctuation of 0.2 m/s (4 % of ship speed, 20 s correlation time) barely
changes the return. The lever is too weak relative to the reward's sensitivity, not the estimator.
Supporting evidence that the estimator does track return variability: the aleatoric std correlates
with |e| (Spearman 0.50), is highest in the first 20 s of every episode when the initial heading
offset must be corrected (`uncertainty_timeseries.png`), and is slightly higher on the held-out
side where tracking is worse.

To test the aleatoric channel properly one would need noise that changes returns: e.g. sigma of
0.5-1 m/s, an actuator with stochastic failure, or a reward with a sharper distance scale (gamma_e).

### 4.3 Epistemic lever: no response (negative result, the important one)

Epistemic std is *lower* on the held-out side (0.68 vs 0.72) although tracking error doubles, and it
is anti-correlated with |e| (-0.15). The ensemble does not know that it is out of distribution.
Three reasons, all defensible in the report:

1. **Seeds share the training distribution and therefore share their bias.** The members disagree
   about details (greedy actions differ in ~70 % of states, because adjacent moment levels have
   nearly identical Q-values), but they extrapolate to the mirrored current in the same way. An
   ensemble of seeds is a poor proxy for a posterior precisely in this regime; Clements et al. use
   a Bayesian treatment for that reason. This is the "simplification we must defend" from CLAUDE.md,
   and the data show its cost.
2. **The shift is mild in observation space.** The current is not observed; a starboard current
   appears as a sign change of v and of the course error. These inputs still lie inside the ranges
   seen in training (port currents also produce both signs during transients), so the networks are
   interpolating, not extrapolating, even though the joint distribution is new.
3. **Four members and a short training budget.** With K = 4 the variance estimate is itself noisy,
   and the members had not fully converged (eval curves still rising at 150k).

### 4.4 Effect of the diverged member

With seed 0 included (seeds 0-2), aleatoric std is 20 and epistemic std 30 (two orders of magnitude
higher), the ensemble-greedy policy degrades to mean |e| 7.9-9.8 m (worse than the baseline), and
both uncertainties "increase" on the held-out side (30 -> 34 and 20 -> 23) simply because the broken
member's outputs drift more there. Taken at face value this would have looked like a positive
epistemic result. It is a useful cautionary example for the report: value-scale sanity checks and
checkpoint selection are mandatory before ensemble statistics mean anything.

## 5. What to say in the report (suggested framing)

- Positive: a standard, small QR-DQN with seven discrete yaw levels learns path following on a
  directionally unstable ship under unobserved current and clearly outperforms LOS-PID, with
  100 % success on held-out current directions. The environment is validated by the baseline.
- Negative, well explained: the Clements-style decomposition on a seed ensemble separates neither
  lever here. Aleatoric uncertainty is correctly small because the task is nearly deterministic;
  epistemic uncertainty fails to flag the held-out side because seed ensembles share bias and the
  shift is mild in observation space.
- Methodological: one of five seeds diverged late; without the sanity filter it would have produced a
  spurious positive result.

## 6. Next steps (if time allows)

1. Keep the best checkpoint (EvalCallback `best_model_save_path`) and train 300k+ steps.
2. Stronger levers: sigma up to 1 m/s; held-out *speed* (Uc > 0.5 m/s) or path curvature instead of,
   or in addition to, direction.
3. Compare the seed ensemble with bootstrapped replay buffers or randomised priors (Osband et al.),
   which are designed to produce disagreement off-distribution.
4. Add ILOS to the baseline for a fairer control comparison.
5. File the two mcsimpy issues (`docs/mcsimpy_findings.md`).
