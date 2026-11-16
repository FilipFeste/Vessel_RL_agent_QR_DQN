"""Phases 6-7: evaluate the LOS-PID baseline, the single agents and the
QR-DQN ensemble on the 2x2 test matrix and the sigma sweep; compute the
aleatoric/epistemic uncertainty along episodes; produce figures and
results/summary.md.

All policies see the same scenarios and the same current-noise realisations
(common random numbers) in every test cell.
"""
import csv, json, os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from sb3_contrib import QRDQN

from vessel_rl.env import GunnerusPathEnv
from vessel_rl.baseline import LOSPIDController
from vessel_rl.scenarios import TEST_MATRIX, SIGMA_SWEEP, TRAIN
from vessel_rl.uncertainty import QRDQNEnsemble

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = pathlib.Path(os.environ.get("OUT_DIR", ROOT / "results"))
LOGS = ROOT / "results" / "logs"
FIG = RES / "figures"
FIG.mkdir(parents=True, exist_ok=True)
N_EVAL = int(os.environ.get("N_EVAL", 20))
MODEL_DIR = pathlib.Path(os.environ.get("MODEL_DIR", ROOT / "results" / "models"))
SEEDS = os.environ.get("SEEDS")  # e.g. "1,2" to restrict the ensemble members

# ---------------------------------------------------------------- policies
model_files = sorted(MODEL_DIR.glob("qrdqn_seed*.zip"))
if SEEDS:
    keep = {int(s) for s in SEEDS.split(",")}
    model_files = [f for f in model_files if int(f.stem.replace("qrdqn_seed", "")) in keep]
models = [QRDQN.load(f, device="cpu") for f in model_files]
seeds = [int(f.stem.replace("qrdqn_seed", "")) for f in model_files]
print("loaded models:", [f.name for f in model_files])
ensemble = QRDQNEnsemble(models)


def policy_baseline(env):
    ctrl = LOSPIDController(env)
    ctrl.reset()
    return lambda obs, info: (ctrl.act(info), None)


def policy_single(k):
    def make(env):
        def act(obs, info):
            a, _ = models[k].predict(obs, deterministic=True)
            return int(a), None
        return act
    return make


def policy_ensemble(env):
    def act(obs, info):
        u = ensemble.act_and_uncertainty(obs)
        return u["action"], u
    return act


POLICIES = {"LOS-PID": policy_baseline, "QR-DQN ensemble": policy_ensemble}
for k, s in enumerate(seeds):
    POLICIES[f"QR-DQN seed {s}"] = policy_single(k)


# ---------------------------------------------------------------- rollouts
def rollout(env, make_policy, scenario, seed):
    obs, info = env.reset(seed=seed, options={"scenario": scenario})
    act = make_policy(env)
    log = dict(ret=0.0, abs_e=[], ale=[], epi=[], dis=[], t=[], e=[], actions=[])
    done = False
    while not done:
        a, u = act(obs, info)
        obs, r, term, trunc, info = env.step(a)
        log["ret"] += r
        log["abs_e"].append(abs(info["cross_track"]))
        log["e"].append(info["cross_track"])
        log["t"].append(info["t"])
        log["actions"].append(info["action"])
        if u is not None:
            log["ale"].append(u["aleatoric_std"])
            log["epi"].append(u["epistemic_std"])
            log["dis"].append(u["action_disagreement"])
        done = term or trunc
    log["outcome"] = info.get("outcome", "timeout")
    log["traj"] = np.array(env.traj)
    return log


def eval_cell(dist, make_policy, n=N_EVAL, cell_seed=0):
    env = GunnerusPathEnv(dist)
    rng = np.random.default_rng(1_000_000 + cell_seed)
    scenarios = [dist.sample(rng) for _ in range(n)]
    logs = [rollout(env, make_policy, sc, seed=50_000 + cell_seed * 1000 + k) for k, sc in enumerate(scenarios)]
    return logs, env


def summarise(logs):
    out = dict(
        success=float(np.mean([l["outcome"] == "success" for l in logs])),
        ret=float(np.mean([l["ret"] for l in logs])),
        ret_std=float(np.std([l["ret"] for l in logs])),
        mean_abs_e=float(np.mean([np.mean(l["abs_e"]) for l in logs])),
        max_abs_e=float(np.mean([np.max(l["abs_e"]) for l in logs])),
        action_changes=float(np.mean([np.mean(np.abs(np.diff(l["actions"]))) for l in logs])),
    )
    if logs[0]["ale"]:
        out["aleatoric_std"] = float(np.mean([np.mean(l["ale"]) for l in logs]))
        out["epistemic_std"] = float(np.mean([np.mean(l["epi"]) for l in logs]))
        out["action_disagreement"] = float(np.mean([np.mean(l["dis"]) for l in logs]))
    return out


# ---------------------------------------------------------------- 1. test matrix
rows = []
cell_logs = {}
for ci, (cell, dist) in enumerate(TEST_MATRIX.items()):
    for pname, mk in POLICIES.items():
        logs, env = eval_cell(dist, mk, cell_seed=ci)
        s = summarise(logs)
        s.update(cell=cell, policy=pname)
        rows.append(s)
        cell_logs[(cell, pname)] = logs
        print(f"{cell:15s} {pname:16s} success={s['success']:.2f} ret={s['ret']:7.1f} mean|e|={s['mean_abs_e']:5.1f}"
              + (f" ale={s['aleatoric_std']:.3f} epi={s['epistemic_std']:.3f}" if "aleatoric_std" in s else ""))

keys = ["cell", "policy", "success", "ret", "ret_std", "mean_abs_e", "max_abs_e", "action_changes",
        "aleatoric_std", "epistemic_std", "action_disagreement"]
with open(RES / "test_matrix.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in keys})

# ---------------------------------------------------------------- 2. sigma sweep (ensemble + baseline)
sweep = []
for si, (cell, dist) in enumerate(SIGMA_SWEEP.items()):
    sigma = dist.sigma[0]
    logs, _ = eval_cell(dist, policy_ensemble, cell_seed=100 + si)
    s = summarise(logs)
    logs_b, _ = eval_cell(dist, policy_baseline, cell_seed=100 + si)
    sb = summarise(logs_b)
    sweep.append(dict(sigma=sigma, **{k: s[k] for k in ("success", "ret", "mean_abs_e", "aleatoric_std", "epistemic_std", "action_disagreement")},
                      baseline_success=sb["success"], baseline_mean_abs_e=sb["mean_abs_e"]))
    print(f"sigma={sigma:.2f}: ens success={s['success']:.2f} mean|e|={s['mean_abs_e']:.1f} ale={s['aleatoric_std']:.3f} epi={s['epistemic_std']:.3f} | baseline success={sb['success']:.2f}")
with open(RES / "sigma_sweep.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(sweep[0].keys()))
    w.writeheader()
    w.writerows(sweep)

# ---------------------------------------------------------------- 3. figures
# 3a. uncertainty bars for the 2x2 matrix
cells = list(TEST_MATRIX)
ens_rows = {r["cell"]: r for r in rows if r["policy"] == "QR-DQN ensemble"}
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
x = np.arange(len(cells))
for ax, key, title in zip(axes, ["aleatoric_std", "epistemic_std", "mean_abs_e"],
                          ["Aleatoric std (quantile spread of ensemble mean)", "Epistemic std (ensemble disagreement)", "Mean |cross-track| [m]"]):
    vals = [ens_rows[c][key] for c in cells]
    ax.bar(x, vals, color=["tab:blue", "tab:blue", "tab:orange", "tab:orange"])
    ax.set_xticks(x)
    ax.set_xticklabels([c.replace("_", "\n") for c in cells], fontsize=8)
    ax.set_title(title, fontsize=9)
fig.suptitle("2x2 test matrix, QR-DQN ensemble (blue: in-distribution current side, orange: held-out side)")
fig.tight_layout()
fig.savefig(FIG / "uncertainty_2x2.png", dpi=130)

# 3b. sigma sweep
fig, ax1 = plt.subplots(figsize=(6, 4))
sig = [r["sigma"] for r in sweep]
ax1.plot(sig, [r["aleatoric_std"] for r in sweep], "o-", label="aleatoric std")
ax1.plot(sig, [r["epistemic_std"] for r in sweep], "s-", label="epistemic std")
ax1.set_xlabel("current fluctuation sigma [m/s] (training range: 0 - 0.2)")
ax1.set_ylabel("std of return estimate")
ax1.axvspan(0, 0.2, color="gray", alpha=0.15, label="training range")
ax1.legend()
ax1.set_title("Uncertainty vs. aleatoric lever (in-distribution side)")
fig.tight_layout()
fig.savefig(FIG / "sigma_sweep.png", dpi=130)

# 3c. uncertainty vs error (all ensemble steps, test matrix)
all_e, all_a, all_p = [], [], []
for cell in cells:
    for l in cell_logs[(cell, "QR-DQN ensemble")]:
        all_e += l["abs_e"]; all_a += l["ale"]; all_p += l["epi"]
all_e, all_a, all_p = map(np.array, (all_e, all_a, all_p))
rho_a = spearmanr(all_e, all_a).correlation
rho_p = spearmanr(all_e, all_p).correlation
bins = np.array([0, 2, 5, 10, 20, 40, 100])
idx = np.digitize(all_e, bins) - 1
fig, ax = plt.subplots(figsize=(6, 4))
centers = [f"{bins[i]}-{bins[i+1]}" for i in range(len(bins) - 1)]
ax.plot(centers, [np.mean(all_a[idx == i]) if np.any(idx == i) else np.nan for i in range(len(bins) - 1)], "o-", label=f"aleatoric (Spearman rho={rho_a:.2f})")
ax.plot(centers, [np.mean(all_p[idx == i]) if np.any(idx == i) else np.nan for i in range(len(bins) - 1)], "s-", label=f"epistemic (Spearman rho={rho_p:.2f})")
ax.set_xlabel("|cross-track error| bin [m]")
ax.set_ylabel("mean std")
ax.set_title("Uncertainty vs. tracking error (test matrix, ensemble policy)")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "uncertainty_vs_error.png", dpi=130)

# 3d. example trajectories per cell: baseline vs ensemble on scenario 0
fig, axes = plt.subplots(2, 2, figsize=(11, 10))
for ax, cell in zip(axes.ravel(), cells):
    dist = TEST_MATRIX[cell]
    env = GunnerusPathEnv(dist)
    sc = dist.sample(np.random.default_rng(1_000_000 + cells.index(cell)))
    lb = rollout(env, policy_baseline, sc, seed=50_000 + cells.index(cell) * 1000)
    trb = lb["traj"]
    le = rollout(env, policy_ensemble, sc, seed=50_000 + cells.index(cell) * 1000)
    env.plot(ax=ax, label=f"QR-DQN ensemble ({le['outcome']}, mean|e|={np.mean(le['abs_e']):.1f} m)")
    ax.plot(trb[:, 1], trb[:, 0], "g-", alpha=0.7, label=f"LOS-PID ({lb['outcome']}, mean|e|={np.mean(lb['abs_e']):.1f} m)")
    ax.legend(fontsize=7)
    ax.set_title(cell + "  " + ax.get_title(), fontsize=9)
fig.tight_layout()
fig.savefig(FIG / "example_trajectories.png", dpi=130)

# 3e. uncertainty time series along one episode, in-dist vs held-out
fig, axes = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
for cell, color in [("port_sigma0.00", "tab:blue"), ("stbd_sigma0.00", "tab:orange"), ("port_sigma0.20", "tab:green")]:
    l = cell_logs[(cell, "QR-DQN ensemble")][0]
    axes[0].plot(l["t"], l["e"], color=color, label=cell)
    axes[1].plot(l["t"], l["ale"], color=color)
    axes[2].plot(l["t"], l["epi"], color=color)
axes[0].set_ylabel("cross-track e [m]"); axes[1].set_ylabel("aleatoric std"); axes[2].set_ylabel("epistemic std")
axes[2].set_xlabel("time [s]")
axes[0].legend(fontsize=8)
fig.suptitle("Uncertainty along one episode per test cell (ensemble policy)")
fig.tight_layout()
fig.savefig(FIG / "uncertainty_timeseries.png", dpi=130)

# 3f. learning curves (EvalCallback: deterministic eval on training dist)
fig, ax = plt.subplots(figsize=(6, 4))
curves = []
for s in seeds:
    f = LOGS / f"seed{s}" / "evaluations.npz"
    if f.exists():
        d = np.load(f)
        curves.append((d["timesteps"], d["results"].mean(axis=1)))
        ax.plot(d["timesteps"], d["results"].mean(axis=1), alpha=0.4, lw=1)
if curves:
    T = curves[0][0]
    M = np.array([np.interp(T, c[0], c[1]) for c in curves])
    ax.plot(T, M.mean(0), "k-", lw=2, label=f"mean of {len(curves)} seeds")
    ax.fill_between(T, M.mean(0) - M.std(0), M.mean(0) + M.std(0), color="k", alpha=0.15, label="+-1 std")
base = [r for r in rows if r["policy"] == "LOS-PID" and r["cell"] == "port_sigma0.00"][0]["ret"]
ax.axhline(base, color="g", ls="--", label="LOS-PID (port, sigma=0)")
ax.set_xlabel("environment steps"); ax.set_ylabel("eval return (5 episodes)"); ax.legend(fontsize=8)
ax.set_title("QR-DQN learning curves, training distribution")
fig.tight_layout()
fig.savefig(FIG / "learning_curves.png", dpi=130)

# ---------------------------------------------------------------- 4. summary.md
with open(RES / "summary.md", "w") as f:
    f.write("# Evaluation summary (auto-generated by scripts/evaluate.py)\n\n")
    f.write(f"Models: {[m.name for m in model_files]}; {N_EVAL} episodes per cell; common random numbers across policies.\n\n")
    f.write("## 2x2 test matrix\n\n| cell | policy | success | return | mean abs e [m] | max abs e [m] | aleatoric std | epistemic std | action disagreement |\n|---|---|---|---|---|---|---|---|---|\n")
    for r in rows:
        f.write(f"| {r['cell']} | {r['policy']} | {r['success']:.2f} | {r['ret']:.1f} +- {r['ret_std']:.1f} | {r['mean_abs_e']:.1f} | {r['max_abs_e']:.1f} | "
                f"{r.get('aleatoric_std', float('nan')):.3f} | {r.get('epistemic_std', float('nan')):.3f} | {r.get('action_disagreement', float('nan')):.2f} |\n")
    f.write("\n## Sigma sweep (ensemble policy, in-distribution current side)\n\n| sigma | success | return | mean abs e | aleatoric std | epistemic std | baseline success | baseline mean abs e |\n|---|---|---|---|---|---|---|---|\n")
    for r in sweep:
        f.write(f"| {r['sigma']:.2f} | {r['success']:.2f} | {r['ret']:.1f} | {r['mean_abs_e']:.1f} | {r['aleatoric_std']:.3f} | {r['epistemic_std']:.3f} | {r['baseline_success']:.2f} | {r['baseline_mean_abs_e']:.1f} |\n")
    f.write(f"\n## Uncertainty vs. error\n\nSpearman rank correlation over all ensemble steps in the test matrix (n={len(all_e)}): "
            f"aleatoric std vs |e|: {rho_a:.3f}; epistemic std vs |e|: {rho_p:.3f}.\n")
json.dump(dict(rho_aleatoric=rho_a, rho_epistemic=rho_p, n_steps=int(len(all_e))), open(RES / "correlations.json", "w"))
print("done; see results/summary.md")
