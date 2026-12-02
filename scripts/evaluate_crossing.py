"""Evaluate the crossing-vessel experiment: the four tests written down in
CLAUDE.md before training.

1. Aleatoric along the episode: sigma_ale vs time-to-CPA (and distance), with
   no-target episodes as reference.
2. Aleatoric calibration: from sampled mid-episode states, M rollouts with a
   fresh hidden intention; empirical std of the discounted return vs predicted
   sigma_ale.
3. Epistemic (EQN analogue): target speed beyond the training range with fixed
   intention; sigma_epi vs speed.
4. Performance (collision rate, mean |e|, return) for baseline, members and
   ensemble on every test set; uncertainty in collision vs non-collision episodes.

Environment variables: N_EVAL (episodes per set, default 20), N_CAL_STATES (25),
N_CAL_ROLLOUTS (25), SEEDS (restrict members), USE_FINAL=1 (final instead of best).
"""
import copy, csv, json, os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from sb3_contrib import QRDQN

from vessel_rl.baseline import make_baseline, hard_starboard
from vessel_rl.setups import get_setup

SETUP = os.environ.get("SETUP", "v1")
_S = get_setup(SETUP)
GunnerusCrossingEnv, TRAIN_X, TEST_ALE, TEST_NO_TARGET, EPI_SPEEDS = _S["env"], _S["train"], _S["test_ale"], _S["no_target"], _S["epi_speeds"]
from vessel_rl.uncertainty import QRDQNEnsemble, value_scale_check

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / os.environ.get("CROSSING_DIR", "results/crossing")
# Evaluate with the same collision penalty the members were trained with.
if os.environ.get("COLLISION_PENALTY"):
    GunnerusCrossingEnv.COLLISION_PENALTY = float(os.environ["COLLISION_PENALTY"])
print(f"evaluating {RES} (setup {SETUP}) with collision penalty {GunnerusCrossingEnv.COLLISION_PENALTY}")
FIG = RES / "figures"
FIG.mkdir(parents=True, exist_ok=True)
N_EVAL = int(os.environ.get("N_EVAL", 20))
N_CAL_STATES = int(os.environ.get("N_CAL_STATES", 25))
N_CAL_ROLLOUTS = int(os.environ.get("N_CAL_ROLLOUTS", 25))
GAMMA = 0.99

# ---------------------------------------------------------------- models + value-scale check
seed_dirs = sorted((RES / "logs").glob("seed*"))
seeds = [int(d.name.replace("seed", "")) for d in seed_dirs]
if os.environ.get("SEEDS"):
    keep = {int(s) for s in os.environ["SEEDS"].split(",")}
    seeds = [s for s in seeds if s in keep]
models, used = [], []
for s in seeds:
    f = RES / "logs" / f"seed{s}" / "best_model.zip"
    if os.environ.get("USE_FINAL") or not f.exists():
        f = RES / "models" / f"qrdqn_final_seed{s}.zip"
    if f.exists():
        models.append(QRDQN.load(f, device="cpu"))
        used.append(s)
print("candidate members:", used)

# observations for the value-scale check: a few random-policy episodes
_env = GunnerusCrossingEnv(TRAIN_X)
obs_batch = []
for k in range(5):
    o, _ = _env.reset(seed=777 + k)
    done = False
    while not done and len(obs_batch) < 2000:
        obs_batch.append(o)
        o, _, t, tr, _ = _env.step(_env.action_space.sample())
        done = t or tr
ok, spreads = value_scale_check(models, np.array(obs_batch))
for s, sp, good in zip(used, spreads, ok):
    print(f"  seed {s}: mean quantile spread {sp:.3f} -> {'ok' if good else 'EXCLUDED (diverged)'}")
members = [m for m, g in zip(models, ok) if g]
member_seeds = [s for s, g in zip(used, ok) if g]
ensemble = QRDQNEnsemble(members)
print("ensemble members:", member_seeds)


# ---------------------------------------------------------------- policies and rollouts
def policy_baseline(env):
    base = make_baseline(env)
    return lambda obs, info: (base(info), None)


def policy_rule(env):
    """LOS-PID plus a hand-written CPA rule (hard starboard when the predicted
    closest point of approach is inside 1.5 R_SAFE within 80 s). Reference
    for what avoidance costs in tracking error; not a tuned COLREG controller."""
    base = make_baseline(env)

    def act(obs, info):
        a = base(info)
        if env.target is not None:
            eta, nu = env.vessel.get_eta(), env.vessel.get_nu()
            c, s = np.cos(eta[2]), np.sin(eta[2])
            v_own = np.array([c * nu[0] - s * nu[1], s * nu[0] + c * nu[1]])
            dp = env.target.pos - eta[:2]
            dv = env.target.velocity - v_own
            t = -dp @ dv / max(dv @ dv, 1e-6)
            d = float(np.linalg.norm(dp + dv * max(t, 0.0)))
            if 0 < t < 80.0 and d < 1.5 * env.R_SAFE:
                a = hard_starboard(env)
        return a, None
    return act


def policy_member(m):
    def make(env):
        return lambda obs, info: (int(m.predict(obs, deterministic=True)[0]), None)
    return make


def policy_ensemble(env):
    def act(obs, info):
        u = ensemble.act_and_uncertainty(obs)
        return u["action"], u
    return act


def rollout(env, make_policy, scenario, seed, obs_info=None):
    """Run one episode (or continue from obs_info if given) and log it."""
    if obs_info is None:
        obs, info = env.reset(seed=seed, options={"scenario": scenario})
    else:
        obs, info = obs_info
    act = make_policy(env)
    L = dict(ret=0.0, disc_ret=0.0, t=[], e=[], d=[], ale=[], epi=[], epiq=[], q=[])
    done, k = False, 0
    while not done:
        a, u = act(obs, info)
        obs, r, term, trunc, info = env.step(a)
        L["ret"] += r
        L["disc_ret"] += GAMMA**k * r
        k += 1
        L["t"].append(info["t"]); L["e"].append(abs(info["cross_track"])); L["d"].append(info["target_dist"])
        if u is not None:
            L["ale"].append(u["aleatoric_std"]); L["epi"].append(u["epistemic_std"]); L["epiq"].append(u["epistemic_q_std"]); L["q"].append(u["q"])
        done = term or trunc
    L["outcome"] = info.get("outcome", "timeout")
    L["min_dist"] = env.min_dist
    L["traj"] = np.array(env.traj)
    return L


def eval_set(dist, make_policy, n=N_EVAL, tag=0):
    env = GunnerusCrossingEnv(dist)
    rng = np.random.default_rng(2_000_000 + tag)
    scs = [dist.sample(rng) for _ in range(n)]
    return [rollout(env, make_policy, sc, seed=60_000 + tag * 1000 + k) for k, sc in enumerate(scs)]


def summarise(logs):
    out = dict(
        collision=float(np.mean([l["outcome"] == "collision" for l in logs])),
        success=float(np.mean([l["outcome"] == "success" for l in logs])),
        ret=float(np.mean([l["ret"] for l in logs])),
        mean_abs_e=float(np.mean([np.mean(l["e"]) for l in logs])),
        min_dist=float(np.mean([l["min_dist"] for l in logs if np.isfinite(l["min_dist"])] or [np.nan])),
    )
    if logs[0]["ale"]:
        for k in ("ale", "epi", "epiq"):
            out[k] = float(np.mean([np.mean(l[k]) for l in logs]))
            out[k + "_max"] = float(np.mean([np.max(l[k]) for l in logs]))
    return out


SETS = {"train": TRAIN_X, "test_ale": TEST_ALE, "no_target": TEST_NO_TARGET, **EPI_SPEEDS}

# ---------------------------------------------------------------- test 4 (performance) + logs reused by 1 and 3
rows, ens_logs = [], {}
for i, (name, dist) in enumerate(SETS.items()):
    lb = eval_set(dist, policy_baseline, tag=i)
    rows.append(dict(set=name, policy="LOS-PID", **summarise(lb)))
    rows.append(dict(set=name, policy="LOS-PID + CPA rule", **summarise(eval_set(dist, policy_rule, tag=i))))
    le = eval_set(dist, policy_ensemble, tag=i)
    ens_logs[name] = le
    rows.append(dict(set=name, policy="QR-DQN ensemble", **summarise(le)))
    if name in ("test_ale", "no_target", "epi_speed10"):
        for m, s in zip(members, member_seeds):
            rows.append(dict(set=name, policy=f"QR-DQN seed {s}", **summarise(eval_set(dist, policy_member(m), tag=i))))
    r = [x for x in rows if x["set"] == name and x["policy"] == "QR-DQN ensemble"][0]
    rb = [x for x in rows if x["set"] == name and x["policy"] == "LOS-PID"][0]
    print(f"{name:12s} ensemble: collision={r['collision']:.2f} success={r['success']:.2f} ret={r['ret']:6.1f} |e|={r['mean_abs_e']:.1f} "
          f"ale={r['ale']:.3f} epi={r['epi']:.3f} epiq={r['epiq']:.3f} | baseline collision={rb['collision']:.2f}")

keys = ["set", "policy", "collision", "success", "ret", "mean_abs_e", "min_dist", "ale", "epi", "epiq", "ale_max", "epi_max", "epiq_max"]
with open(RES / "performance.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in keys})

# ---------------------------------------------------------------- test 1: sigma_ale along the episode
bins = np.arange(-120, 125, 10)
acc = {k: [[] for _ in range(len(bins) - 1)] for k in ("ale", "epi")}
dbins = np.array([0, 100, 200, 300, 500, 800, 1200, 1600])
dacc = {k: [[] for _ in range(len(dbins) - 1)] for k in ("ale", "epi")}
for l in ens_logs["test_ale"]:
    d = np.array(l["d"]); t = np.array(l["t"])
    t_cpa = t[int(np.argmin(d))]
    idx = np.digitize(t - t_cpa, bins) - 1
    didx = np.digitize(d, dbins) - 1
    for k in ("ale", "epi"):
        v = np.array(l[k])
        for b in range(len(bins) - 1):
            acc[k][b] += v[idx == b].tolist()
        for b in range(len(dbins) - 1):
            dacc[k][b] += v[didx == b].tolist()
ref = {k: float(np.mean([np.mean(l[k]) for l in ens_logs["no_target"]])) for k in ("ale", "epi")}
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
centers = 0.5 * (bins[:-1] + bins[1:])
for ax, k, title in zip(axes, ("ale", "epi"), ("Aleatoric std", "Epistemic std (Clements)")):
    mean = [np.mean(v) if v else np.nan for v in acc[k]]
    sd = [np.std(v) if v else np.nan for v in acc[k]]
    ax.plot(centers, mean, "o-", label="target present (test_ale)")
    ax.fill_between(centers, np.array(mean) - np.array(sd), np.array(mean) + np.array(sd), alpha=0.2)
    ax.axhline(ref[k], color="gray", ls="--", label=f"no-target reference ({ref[k]:.3f})")
    ax.axvline(0, color="k", lw=0.5)
    ax.set_xlabel("time relative to closest point of approach [s]"); ax.set_title(title); ax.legend(fontsize=8)
fig.suptitle("Test 1: uncertainty along the encounter (ensemble policy)")
fig.tight_layout(); fig.savefig(FIG / "test1_uncertainty_vs_time_to_cpa.png", dpi=130)
# per-bin statistics for re-plotting (paper figures); same numbers as the plot above
json.dump(dict(centers=centers.tolist(), ref=ref,
               **{f"{k}_{s}": [float(f(v)) if v else None for v in acc[k]] for k in ("ale", "epi")
                  for s, f in (("mean", np.mean), ("sd", np.std))},
               **{f"{k}_n": [len(v) for v in acc[k]] for k in ("ale", "epi")}),
          open(RES / "test1_bins.json", "w"), indent=1)

fig, ax = plt.subplots(figsize=(6, 4))
dc = [f"{dbins[i]}-{dbins[i+1]}" for i in range(len(dbins) - 1)]
ax.plot(dc, [np.mean(v) if v else np.nan for v in dacc["ale"]], "o-", label="aleatoric")
ax.plot(dc, [np.mean(v) if v else np.nan for v in dacc["epi"]], "s-", label="epistemic")
ax.axhline(ref["ale"], color="tab:blue", ls="--", lw=0.8); ax.axhline(ref["epi"], color="tab:orange", ls="--", lw=0.8)
ax.set_xlabel("distance to target [m]"); ax.set_ylabel("std"); ax.legend(); ax.set_title("Test 1: uncertainty vs distance (dashed: no-target reference)")
fig.tight_layout(); fig.savefig(FIG / "test1_uncertainty_vs_distance.png", dpi=130)

# ---------------------------------------------------------------- test 2: calibration
def conditional_intention(rng, t_cross, t0):
    """Sample a hidden intention from the training prior, conditioned on what
    the agent has seen: no manoeuvre before t0 (rejection sampling). This is
    the distribution the agent's return distribution should reflect at t0."""
    while True:
        it = TEST_ALE.sample_intention(rng, t_cross)
        if it.kind == "none" or it.t_man >= t0:
            return it


cal = []
env = GunnerusCrossingEnv(TEST_ALE)
rng = np.random.default_rng(31337)
for i in range(N_CAL_STATES):
    sc = TEST_ALE.sample(rng)
    obs, info = env.reset(seed=70_000 + i, options={"scenario": sc})
    t0 = rng.uniform(0.2, 0.9) * sc.t_cross
    act = policy_ensemble(env)
    done = False
    while info["t"] < t0 and not done:
        a, _ = act(obs, info)
        obs, _, term, trunc, info = env.step(a)
        done = term or trunc
    if done:
        continue
    u = ensemble.act_and_uncertainty(obs)
    G = []
    for m in range(N_CAL_ROLLOUTS):
        e2 = copy.deepcopy(env)
        if not e2.target.manoeuvred:  # if it already manoeuvred, the intention is revealed: keep it
            e2.target.resample_intention(conditional_intention(rng, sc.t_cross, info["t"]))
        L = rollout(e2, policy_ensemble, None, None, obs_info=(obs.copy(), dict(info)))
        G.append(L["disc_ret"])
    cal.append(dict(t0=info["t"], t_cross=sc.t_cross, dist=info["target_dist"], q=u["q"], emp_mean=float(np.mean(G)), emp_std=float(np.std(G)),
                    ale=u["aleatoric_std"], epi=u["epistemic_std"], epiq=u["epistemic_q_std"]))
    print(f"  cal state {i}: t0={info['t']:.0f}s dist={info['dist'] if 'dist' in info else info['target_dist']:.0f}m  emp std={np.std(G):.2f}  pred ale={u['aleatoric_std']:.3f} epi={u['epistemic_std']:.3f}  Q={u['q']:.1f} emp mean={np.mean(G):.1f}")
with open(RES / "calibration.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cal[0].keys())); w.writeheader(); w.writerows(cal)
emp = np.array([c["emp_std"] for c in cal]); pa = np.array([c["ale"] for c in cal]); pe = np.array([c["epi"] for c in cal])
rho_cal_ale = spearmanr(emp, pa).correlation; rho_cal_epi = spearmanr(emp, pe).correlation
fig, ax = plt.subplots(figsize=(5.5, 5))
ax.scatter(pa, emp, label=f"aleatoric (Spearman {rho_cal_ale:.2f})")
ax.scatter(pe, emp, marker="s", label=f"epistemic (Spearman {rho_cal_epi:.2f})")
lim = max(emp.max(), pa.max(), pe.max()) * 1.05
ax.plot([0, lim], [0, lim], "k--", lw=0.8, label="perfect calibration")
ax.set_xlabel("predicted std of discounted return"); ax.set_ylabel(f"empirical std over {N_CAL_ROLLOUTS} rollouts with fresh intention")
ax.set_title("Test 2: calibration from mid-episode states"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(FIG / "test2_calibration.png", dpi=130)

# ---------------------------------------------------------------- test 3: epistemic vs target speed
speeds = sorted(float(k.replace("epi_speed", "")) for k in EPI_SPEEDS)
ep_rows = [[r for r in rows if r["set"] == f"epi_speed{v:.0f}" and r["policy"] == "QR-DQN ensemble"][0] for v in speeds]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(speeds, [r["epi"] for r in ep_rows], "s-", label="epistemic (Clements, per-quantile)")
axes[0].plot(speeds, [r["epiq"] for r in ep_rows], "d-", label="epistemic (std of member Q)")
axes[0].plot(speeds, [r["ale"] for r in ep_rows], "o-", label="aleatoric")
axes[0].axvspan(2, 5, color="gray", alpha=0.15, label="training speed range")
axes[0].set_xlabel("target speed [m/s] (intention fixed)"); axes[0].set_ylabel("mean std over episode"); axes[0].legend(fontsize=8)
axes[1].plot(speeds, [r["collision"] for r in ep_rows], "x-", label="ensemble collision rate")
axes[1].plot(speeds, [[x for x in rows if x["set"] == f"epi_speed{v:.0f}" and x["policy"] == "LOS-PID"][0]["collision"] for v in speeds], "x--", color="g", label="LOS-PID collision rate")
axes[1].axvspan(2, 5, color="gray", alpha=0.15); axes[1].set_xlabel("target speed [m/s]"); axes[1].legend(fontsize=8)
fig.suptitle("Test 3: epistemic lever (target speed beyond training range)")
fig.tight_layout(); fig.savefig(FIG / "test3_epistemic_vs_speed.png", dpi=130)

# ---------------------------------------------------------------- collisions vs uncertainty
col, nocol = {"ale": [], "epi": []}, {"ale": [], "epi": []}
for name in ["test_ale"] + list(EPI_SPEEDS):
    for l in ens_logs[name]:
        for k in ("ale", "epi"):
            (col if l["outcome"] == "collision" else nocol)[k].append(np.max(l[k]))
coll_stats = {k: dict(collision_max_mean=float(np.mean(col[k])) if col[k] else np.nan, n_collision=len(col[k]),
                      no_collision_max_mean=float(np.mean(nocol[k])), n_no_collision=len(nocol[k])) for k in ("ale", "epi")}

# ---------------------------------------------------------------- learning curves
fig, ax = plt.subplots(figsize=(6, 4))
curves = []
for s in used:
    f = RES / "logs" / f"seed{s}" / "evaluations.npz"
    if f.exists():
        d = np.load(f); curves.append((d["timesteps"], d["results"].mean(axis=1))); ax.plot(d["timesteps"], d["results"].mean(axis=1), alpha=0.4, lw=1, label=f"seed {s}")
if curves:
    T = curves[0][0]; M = np.array([np.interp(T, c[0], c[1]) for c in curves])
    ax.plot(T, M.mean(0), "k-", lw=2, label="mean"); ax.fill_between(T, M.mean(0) - M.std(0), M.mean(0) + M.std(0), color="k", alpha=0.15)
ax.axhline([r for r in rows if r["set"] == "train" and r["policy"] == "LOS-PID"][0]["ret"], color="g", ls="--", label="LOS-PID (train)")
ax.set_xlabel("environment steps"); ax.set_ylabel("eval return (10 episodes)"); ax.legend(fontsize=7); ax.set_title("Crossing env: QR-DQN learning curves")
fig.tight_layout(); fig.savefig(FIG / "learning_curves.png", dpi=130)

# example trajectories
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
env = GunnerusCrossingEnv(TEST_ALE); rng = np.random.default_rng(99)
for k, ax in enumerate(axes.ravel()):
    sc = TEST_ALE.sample(rng)
    L = rollout(env, policy_ensemble, sc, seed=80_000 + k)
    env.plot(ax=ax, label=f"ensemble ({L['outcome']})")
    ax2 = ax.inset_axes([0.62, 0.05, 0.35, 0.25]); ax2.plot(L["t"], L["ale"], lw=0.8); ax2.set_title("sigma_ale(t)", fontsize=7); ax2.tick_params(labelsize=6)
fig.tight_layout(); fig.savefig(FIG / "example_trajectories.png", dpi=120)

# ---------------------------------------------------------------- summary
with open(RES / "summary.md", "w") as f:
    f.write("# Crossing experiment: evaluation summary (auto-generated)\n\n")
    f.write(f"Members used: seeds {member_seeds} (value-scale check: {dict(zip(used, [round(float(x),3) for x in spreads]))}); {N_EVAL} episodes per set.\n\n")
    f.write("## Test 4: performance\n\n| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |\n|---|---|---|---|---|---|---|---|---|---|\n")
    for r in rows:
        f.write(f"| {r['set']} | {r['policy']} | {r['collision']:.2f} | {r['success']:.2f} | {r['ret']:.1f} | {r['mean_abs_e']:.1f} | {r['min_dist']:.0f} | "
                f"{r.get('ale', float('nan')):.3f} | {r.get('epi', float('nan')):.3f} | {r.get('epiq', float('nan')):.3f} |\n")
    f.write("\n## Test 1: uncertainty along the encounter (ensemble, test_ale)\n\n| t - t_CPA [s] | ale | epi |\n|---|---|---|\n")
    for c, a, e in zip(centers, acc["ale"], acc["epi"]):
        if a:
            f.write(f"| {c:+.0f} | {np.mean(a):.3f} | {np.mean(e):.3f} |\n")
    f.write(f"\nNo-target reference: ale {ref['ale']:.3f}, epi {ref['epi']:.3f}.\n")
    f.write(f"\n## Test 2: calibration ({len(cal)} states x {N_CAL_ROLLOUTS} rollouts)\n\n")
    f.write(f"Empirical std of discounted return: mean {emp.mean():.2f} (range {emp.min():.2f}-{emp.max():.2f}). Predicted aleatoric std: mean {pa.mean():.3f}; "
            f"epistemic: mean {pe.mean():.3f}. Spearman(emp, ale) = {rho_cal_ale:.2f}; Spearman(emp, epi) = {rho_cal_epi:.2f}.\n")
    f.write("\n## Test 3: epistemic vs target speed (intention fixed)\n\n| speed | collision | mean abs e | ale | epi | epi_q |\n|---|---|---|---|---|---|\n")
    for v, r in zip(speeds, ep_rows):
        f.write(f"| {v:.0f} | {r['collision']:.2f} | {r['mean_abs_e']:.1f} | {r['ale']:.3f} | {r['epi']:.3f} | {r['epiq']:.3f} |\n")
    f.write("\n## Uncertainty in collision vs non-collision episodes (max over episode)\n\n")
    for k, v in coll_stats.items():
        f.write(f"- {k}: collisions (n={v['n_collision']}) mean max {v['collision_max_mean']:.3f}; no collision (n={v['n_no_collision']}) mean max {v['no_collision_max_mean']:.3f}\n")
json.dump(dict(rho_cal_ale=float(rho_cal_ale), rho_cal_epi=float(rho_cal_epi), coll_stats=coll_stats, members=member_seeds), open(RES / "stats.json", "w"), indent=1)
print("done; see results/crossing/summary.md")
