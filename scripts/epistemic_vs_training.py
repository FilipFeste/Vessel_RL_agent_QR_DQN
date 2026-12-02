"""Epistemic uncertainty against training progress (setup v2, test 3b).

Expectation (written before running): sigma_epi, the disagreement between the K
members, should *fall* with the number of training steps on states from the
training distribution, and stay higher on out-of-distribution states (target at
10 m/s, intention fixed). Checkpoints come from CheckpointCallback in
scripts/train_crossing.py (ckpt_<steps>_steps.zip in results/<run>/logs/seed<k>/).

Usage: SETUP=v2 CROSSING_DIR=results/crossing_v2 python scripts/epistemic_vs_training.py
"""
import os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sb3_contrib import QRDQN
from vessel_rl.setups import get_setup
from vessel_rl.uncertainty import QRDQNEnsemble

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / os.environ.get("CROSSING_DIR", "results/crossing_v2")
S = get_setup(os.environ.get("SETUP", "v2"))
Env = S["env"]
N_EP = int(os.environ.get("N_EP", 10))

# fixed set of states per test set, collected once with the scripted LOS-PID (policy-independent)
from vessel_rl.baseline import make_baseline
def collect_states(dist, n=N_EP, seed=0):
    env = Env(dist); base = make_baseline(env); rng = np.random.default_rng(seed); obs_all = []
    for k in range(n):
        sc = dist.sample(rng); obs, info = env.reset(seed=seed * 1000 + k, options={"scenario": sc}); done = False
        while not done:
            obs_all.append(obs); obs, r, te, tr, info = env.step(base(info)); done = te or tr
    return np.array(obs_all)

sets = {"train": S["train"], "no_target": S["no_target"], "epi_speed10": S["epi_speeds"]["epi_speed10"]}
states = {k: collect_states(d) for k, d in sets.items()}
print({k: len(v) for k, v in states.items()})

seeds = sorted(int(p.name[4:]) for p in (RES / "logs").glob("seed*"))
steps = sorted({int(m.group(1)) for p in (RES / "logs" / f"seed{seeds[0]}").glob("ckpt_*_steps.zip") for m in [re.search(r"ckpt_(\d+)_steps", p.name)]})
print("seeds", seeds, "checkpoints", steps)

rows = []
for st in steps:
    paths = [RES / "logs" / f"seed{s}" / f"ckpt_{st}_steps.zip" for s in seeds]
    if not all(p.exists() for p in paths):
        continue
    ens = QRDQNEnsemble([QRDQN.load(p, device="cpu") for p in paths])
    row = {"steps": st}
    for k, X in states.items():
        epi_l, ale_l = [], []
        for x in X[:: max(1, len(X) // 400)]:  # subsample to ~400 states
            u = ens.act_and_uncertainty(x)
            epi_l.append(u["epistemic_std"]); ale_l.append(u["aleatoric_std"])
        epi, ale = float(np.mean(epi_l)), float(np.mean(ale_l))
        row[f"epi_{k}"] = epi; row[f"ale_{k}"] = ale
    rows.append(row); print(row)

(RES / "figures").mkdir(exist_ok=True)
with open(RES / "epistemic_vs_training.md", "w") as f:
    f.write("| steps | " + " | ".join(f"epi {k} | ale {k}" for k in sets) + " |\n|---|" + "---|---|" * len(sets) + "\n")
    for r in rows:
        f.write(f"| {r['steps']} | " + " | ".join(f"{r[f'epi_{k}']:.2f} | {r[f'ale_{k}']:.2f}" for k in sets) + " |\n")
fig, ax = plt.subplots(figsize=(5, 3.2))
for k in sets:
    ax.plot([r["steps"] for r in rows], [r[f"epi_{k}"] for r in rows], "o-", label=k)
ax.set_xlabel("training steps"); ax.set_ylabel("sigma_epi (ensemble, Clements)"); ax.legend(); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(RES / "figures" / "epistemic_vs_training.png", dpi=150)
print("written", RES / "epistemic_vs_training.md")
