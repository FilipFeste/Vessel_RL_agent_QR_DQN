# Vessel_RL_agent_QR_DQN

Path following for R/V Gunnerus (3DOF maneuvering model from
[mcsimpy](https://github.com/NTNU-MCS/mcsimpy), commit `3348bf1`) under ocean current,
with a distributional RL agent (QR-DQN, `sb3-contrib`) and an ensemble-based separation of
aleatoric and epistemic uncertainty (Clements et al. 2019). A classical LOS + PID baseline
runs in the same environment.

Read in this order: `CLAUDE.md` (decisions and plan), `docs/design.md` (environment, agent,
experiment), `docs/mcsimpy_findings.md` (simulator checks), `RESULTS.md` (results and discussion),
`results/summary.md` (auto-generated tables).

## Layout

```
vessel_rl/
  path.py         random gentle paths, projection, cross-track and heading errors
  current.py      mean current + Ornstein-Uhlenbeck fluctuations (sigma)
  scenarios.py    training distribution and the 2x2 test matrix (explicit, seeded)
  env.py          gymnasium.Env around mcsimpy (Discrete(7) yaw moment, 1 s decisions)
  baseline.py     LOS guidance + PID heading controller
  uncertainty.py  QR-DQN ensemble: greedy action, aleatoric and epistemic std
scripts/
  explore_gunnerus.py, diagnose_current_term.py   phase 1: model characterisation
  check_env.py, tune_baseline.py, debug_episode.py phases 3-4: env check and baseline
  train.py, train_all.py                           phase 5: QR-DQN, K seeds in parallel
  evaluate.py                                      phases 6-7: test matrix, sweeps, figures
results/
  models/qrdqn_seed{k}.zip, test_matrix.csv, sigma_sweep.csv, summary.md, figures/
```

## Setup (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
PyTorch CPU wheels are enough (`--index-url https://download.pytorch.org/whl/cpu`).

## Reproduce

```powershell
.\.venv\Scripts\python.exe scripts\explore_gunnerus.py       # model checks (optional)
.\.venv\Scripts\python.exe scripts\check_env.py              # check_env + baseline plots
.\.venv\Scripts\python.exe scripts\train_all.py --seeds 0 1 2 --steps 150000
.\.venv\Scripts\python.exe scripts\train_all.py --seeds 3 4 --steps 150000
$env:SEEDS = "1,2,3,4"; .\.venv\Scripts\python.exe scripts\evaluate.py   # tables + figures
```

Training three seeds in parallel takes about 11 min on a 4-core laptop; evaluation about 4 min.
`evaluate.py` reads `SEEDS` (members to use), `N_EVAL` (episodes per cell), `MODEL_DIR` and `OUT_DIR`
from the environment. Seed 0 diverged late in training and is excluded (see `RESULTS.md`); the
evaluation including it is kept in `results/ensemble_k3_incl_seed0/`, and `results/ensemble_k2/`
holds the first check with seeds 1-2 only.

## Conventions

- NED frame, z down, heading psi positive clockwise; starboard is +y in body.
- `beta_rel` is the direction the current flows *towards*, relative to the initial path tangent.
  `beta_rel` in (0, 180) deg = water moves to starboard = current *from port* (training sector).
- Cross-track error e > 0 means the vessel is starboard of the path.
