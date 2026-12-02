# Task for Claude Code: presentation figures for sigma_ale and sigma_epi

Filip needs figures for the TMR06 presentation (8 min) that show how the two
uncertainty estimates are read from the ensemble's K x N quantile table.
The script `presentation_uncertainty_figs.py` (attached) does this. It was written
against `vessel_rl/uncertainty.py`, `vessel_rl/setups.py`,
`vessel_rl/scenarios_crossing.py` and `scripts/evaluate_crossing.py` as they are
on Filip's PC (25 Nov 2026) and smoke-tested with stub modules, not with the real
models.

## Steps

1. Copy the script to `scripts/presentation_uncertainty_figs.py`. Do not change
   any other file. Do not commit (Filip decides).
2. Run from the repository root in Git Bash (takes a few minutes; use
   `scripts/keep_awake.py` if it runs long):

       SETUP=v5 CROSSING_DIR=results/crossing_v5 ROTATE=1 .venv/Scripts/python.exe scripts/presentation_uncertainty_figs.py

   If `results/crossing_v5/logs/seed*/best_model.zip` are not where the script
   expects them, use the same model paths as `evaluate_crossing.py` (same logic).
3. Check the console output:
   - the ensemble members should be seeds 0-4 (as in the paper);
   - for each of the four cases the script prints sigma_ale, sigma_epi, their
     percentile ranks and a WARNING if a case is not clearly in its quadrant;
   - `crossings` = number of places where the ensemble-mean quantiles decrease.
4. Look at the figures in `results/crossing_v5/figures/presentation/`:
   `grid2x2_real.png`, `grid2x2_constructed.png`, `table3d_step1-3.png`,
   `table3d_rotation.gif/.mp4`.
5. Report to Filip, in Norwegian:
   - the four selected states (set, time relative to CPA, sigma_ale, sigma_epi);
   - any WARNING, and whether `PREFER=0` gives a cleaner flat/disagree or
     stair/disagree case (run once with `PREFER=0` only if a warning appears,
     and report both; do not pick silently);
   - whether the 3D view is readable; if not, adjust only the view angle
     (`elev`, `azim` in `draw3d`) or line widths, not the data;
   - whether the sigma values are consistent with the paper (sigma_ale about 2
     without a target, about 55 early in the encounter, about 5 after passing;
     sigma_epi baseline about 14 without and 27-29 with a target).

## Rules

- The definitions of sigma_ale and sigma_epi must stay identical to
  `vessel_rl/uncertainty.py` (Clements et al.). Do not sort the quantiles before
  computing anything.
- Figure text is in English (slides are in English); report to Filip in Norwegian.
- The constructed grid must keep its label "Illustration (constructed, not
  simulation data)".
- "Agree" for the real data means "among the lowest sigma_epi in the logged
  states"; sigma_epi is never low in absolute terms with this seed-only ensemble.
