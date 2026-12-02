"""Presentation figures: how sigma_ale and sigma_epi are read from the ensemble's
K x N quantile table.

Outputs (in <CROSSING_DIR>/figures/presentation/):
  grid2x2_constructed.png/.pdf  constructed illustration of the four cases
                                (flat/stair x agree/disagree), clearly labelled
  grid2x2_real.png/.pdf         the same four cases from the trained ensemble,
                                found by searching logged evaluation states
  table3d_step1/2/3.png         3D view of the K x N table for one real state:
                                1 members, 2 + mean curve and +-sigma_ale,
                                3 + per-quantile disagreement (sigma_epi)
  table3d_rotation.gif (.mp4)   optional, ROTATE=1
  selected_states.json          the four chosen states with context and sigmas

The uncertainty definitions are exactly those in vessel_rl/uncertainty.py
(Clements et al.): sigma_ale^2 = Var_i(mean_k theta[k,i]),
sigma_epi^2 = mean_i Var_k(theta[k,i]), for the ensemble's greedy action.
Quantile values are discounted returns-to-go (gamma = 0.99 per decision).
Quantiles are plotted as the network outputs them (not sorted), so the plot
and the sigmas use the same numbers; the script reports any quantile crossing.

Run from the repository root (Git Bash):
  SETUP=v5 CROSSING_DIR=results/crossing_v5 .venv/Scripts/python.exe scripts/presentation_uncertainty_figs.py

Environment variables:
  N_EP      episodes per scenario set (default 10)
  PREFER    1 (default): search each case within the situation that matches the
            story (see PREFER_RULES); 0: search all logged states
  QUAD3D    case used for the 3D figures (default stair_disagree)
  ROTATE    1: also write a rotation GIF (and MP4 if ffmpeg is available)
  SEEDS, USE_FINAL, COLLISION_PENALTY: as in evaluate_crossing.py
"""
import dataclasses, json, os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sb3_contrib import QRDQN

from vessel_rl.setups import get_setup
from vessel_rl.uncertainty import QRDQNEnsemble, value_scale_check

SETUP = os.environ.get("SETUP", "v5")
_S = get_setup(SETUP)
Env = _S["env"]
if os.environ.get("COLLISION_PENALTY"):
    Env.COLLISION_PENALTY = float(os.environ["COLLISION_PENALTY"])
ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / os.environ.get("CROSSING_DIR", "results/crossing_v5")
OUT = RES / "figures" / "presentation"
OUT.mkdir(parents=True, exist_ok=True)
N_EP = int(os.environ.get("N_EP", 10))
PREFER = os.environ.get("PREFER", "1") == "1"
QUAD3D = os.environ.get("QUAD3D", "stair_disagree")
ROTATE = os.environ.get("ROTATE", "0") == "1"

# Slide style: large fonts, consistent colours (members grey-blue, ensemble mean
# blue, aleatoric green, epistemic orange).
plt.rcParams.update({"font.size": 13, "axes.titlesize": 14, "axes.labelsize": 13,
                     "legend.fontsize": 11, "savefig.dpi": 200, "savefig.bbox": "tight"})
C_MEM, C_MEAN, C_ALE, C_EPI = "#7aa3d6", "#2a78d6", "#1baf7a", "#eb6834"

# ----------------------------------------------------------------------------- ensemble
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
_env = Env(_S["train"])
obs_batch = []
for k in range(5):
    o, _ = _env.reset(seed=777 + k)
    done = False
    while not done and len(obs_batch) < 2000:
        obs_batch.append(o)
        o, _, t, tr, _ = _env.step(_env.action_space.sample())
        done = t or tr
ok, _ = value_scale_check(models, np.array(obs_batch))
members = [m for m, g in zip(models, ok) if g]
member_seeds = [s for s, g in zip(used, ok) if g]
ens = QRDQNEnsemble(members)
K = len(members)
print("ensemble members:", member_seeds)


def sigmas(th):
    """th: (K, N) quantiles of one action. Same definitions as uncertainty.py."""
    ale = float(np.var(th.mean(axis=0)))
    epi = float(np.mean(np.var(th, axis=0)))
    return np.sqrt(ale), np.sqrt(epi)


# ----------------------------------------------------------------------------- collect states
sets = {"no_target": _S["no_target"], "test_ale": _S["test_ale"]}
for v in (5, 8, 10):
    key = f"epi_speed{v}"
    if key in _S["epi_speeds"]:
        sets[key] = _S["epi_speeds"][key]
for v in (8.0, 10.0):  # hidden intention at speeds outside training (only used for this figure)
    sets[f"hidden_speed{v:.0f}"] = dataclasses.replace(_S["test_ale"], name=f"hidden_speed{v:.0f}", speed=(v, v))

states = []  # dicts with context; thetas stored separately
thetas = []
for si, (name, dist) in enumerate(sets.items()):
    env = Env(dist)
    rng = np.random.default_rng(5_000_000 + si)
    for ep in range(N_EP):
        sc = dist.sample(rng)
        obs, info = env.reset(seed=90_000 + si * 1000 + ep, options={"scenario": sc})
        ep_rows, done = [], False
        while not done:
            th_all = ens.quantiles(obs)  # (K, N, A)
            a = int(np.argmax(th_all.mean(axis=(0, 1))))
            th = th_all[:, :, a]
            sa, se = sigmas(th)
            ep_rows.append(dict(set=name, episode=ep, t=float(info["t"]), dist=float(info.get("target_dist", np.inf)),
                                has_target=bool(sc.has_target), target_speed=float(sc.speed) if sc.has_target else None,
                                intention=sc.intention.kind if sc.has_target else None,
                                tcpa=float(info.get("tcpa", np.nan)), d_cpa=float(info.get("d_cpa", np.nan)),
                                action=a, ale=sa, epi=se, n_crossings=int(np.sum(np.diff(th.mean(axis=0)) < 0))))
            thetas.append(th)
            obs, r, term, trunc, info = env.step(a)
            done = term or trunc
        d = np.array([r["dist"] for r in ep_rows])
        t_cpa = ep_rows[int(np.argmin(d))]["t"] if np.isfinite(d).any() else None
        for r in ep_rows:
            r["t_rel_cpa"] = (r["t"] - t_cpa) if t_cpa is not None else None
            r["outcome"] = info.get("outcome", "end of path")
        states += ep_rows
    print(f"  {name}: {N_EP} episodes")
thetas = np.array(thetas)
ale = np.array([s["ale"] for s in states]); epi = np.array([s["epi"] for s in states])
rank = lambda x: np.argsort(np.argsort(x)) / (len(x) - 1)  # percentile rank in [0, 1]
pa, pe = rank(ale), rank(epi)
print(f"collected {len(states)} states; sigma_ale {ale.min():.1f}-{ale.max():.1f}, sigma_epi {epi.min():.1f}-{epi.max():.1f}")

# ----------------------------------------------------------------------------- pick the four cases
QUADS = {  # name: (score to minimise, title)
    "flat_agree": (pa + pe, "Low $\\sigma_{ale}$, members agree"),
    "flat_disagree": (pa - pe, "Low $\\sigma_{ale}$, members disagree"),
    "stair_agree": (pe - pa, "High $\\sigma_{ale}$, members agree"),
    "stair_disagree": (-(pa + pe), "High $\\sigma_{ale}$, members disagree"),
}
trel = lambda s: s["t_rel_cpa"] if s["t_rel_cpa"] is not None else np.nan
PREFER_RULES = {  # the situation each case is expected in (CLAUDE.md / paper results)
    "flat_agree": lambda s: s["set"] == "no_target",
    "flat_disagree": lambda s: s["set"] == "test_ale" and trel(s) > 30,
    "stair_agree": lambda s: s["set"] == "test_ale" and trel(s) < -20,
    "stair_disagree": lambda s: s["set"] in ("hidden_speed8", "hidden_speed10", "epi_speed8", "epi_speed10") and trel(s) < 0,
}
picked = {}
for q, (score, title) in QUADS.items():
    idx = np.arange(len(states))
    if PREFER:
        cand = np.array([i for i in idx if PREFER_RULES[q](states[i])], dtype=int)
        if len(cand) == 0:
            print(f"  {q}: no state matches the preferred situation; searching all states")
            cand = idx
    else:
        cand = idx
    i = int(cand[np.argmin(score[cand])])
    picked[q] = i
    s = states[i]
    lo_hi = lambda p: "low" if p < 1 / 3 else ("high" if p > 2 / 3 else "MIDDLE")
    print(f"  {q:15s} set={s['set']:15s} t-t_cpa={trel(s):6.0f}s  sigma_ale={s['ale']:5.1f} (rank {pa[i]:.2f}, {lo_hi(pa[i])})"
          f"  sigma_epi={s['epi']:5.1f} (rank {pe[i]:.2f}, {lo_hi(pe[i])})  crossings={s['n_crossings']}")
    want = {"flat_agree": ("low", "low"), "flat_disagree": ("low", "high"), "stair_agree": ("high", "low"), "stair_disagree": ("high", "high")}[q]
    if (lo_hi(pa[i]), lo_hi(pe[i])) != want:
        print(f"    WARNING: {q} is not clearly in its quadrant ({lo_hi(pa[i])}, {lo_hi(pe[i])}); say so on the slide or try PREFER=0")
json.dump({q: dict(**states[i], ale_rank=float(pa[i]), epi_rank=float(pe[i]), theta=thetas[i].tolist()) for q, i in picked.items()},
          open(OUT / "selected_states.json", "w"), indent=1, default=float)

# ----------------------------------------------------------------------------- 2x2 grid
N = thetas.shape[2]  # thetas: (states, K, N)
taus = (2 * np.arange(N) + 1) / (2 * N)


def context(s):
    if not s["has_target"]:
        return "no target vessel"
    txt = f"target {s['target_speed']:.0f} m/s, " + ("hidden intention" if s["set"].startswith(("test_ale", "hidden")) else "fixed intention")
    return txt + f", t - t$_{{CPA}}$ = {trel(s):.0f} s"


def panel(ax, th, title, sub, span):
    m = th.mean(axis=0)
    for k in range(th.shape[0]):
        ax.step(taus, th[k], where="mid", color=C_MEM, lw=1, alpha=0.8, label="ensemble members" if k == 0 else None)
    for i in range(N):  # per-quantile disagreement
        ax.plot([taus[i], taus[i]], [th[:, i].min(), th[:, i].max()], color=C_EPI, lw=1.6, alpha=0.7,
                label="disagreement per quantile" if i == 0 else None)
    ax.step(taus, m, where="mid", color=C_MEAN, lw=3, label="ensemble mean")
    q, sa = m.mean(), np.sqrt(np.var(m))
    for y, ls in ((q, "-"), (q - sa, "--"), (q + sa, "--")):
        ax.axhline(y, color=C_ALE, lw=1.3, ls=ls, label=("Q and $\\pm\\sigma_{ale}$" if ls == "-" else None))
    sa_, se_ = sigmas(th)
    ax.set_title(f"{title}\n$\\sigma_{{ale}}$ = {sa_:.0f},  $\\sigma_{{epi}}$ = {se_:.0f}")
    ax.text(0.02, 0.03, sub, transform=ax.transAxes, fontsize=10, color="0.35")
    c = 0.5 * (th.max() + th.min())
    ax.set_ylim(c - span / 2, c + span / 2)  # same y-span in all panels: steepness is comparable
    ax.set_xlim(0, 1)


def grid(data, subs, fname, suptitle):
    span = 1.15 * max(d.max() - d.min() for d in data.values())
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), sharex=True)
    order = [["flat_agree", "flat_disagree"], ["stair_agree", "stair_disagree"]]
    for r in range(2):
        for c in range(2):
            q = order[r][c]
            panel(axes[r, c], data[q], QUADS[q][1], subs[q], span)
    for ax in axes[1]:
        ax.set_xlabel("quantile level $\\hat\\tau$")
    for ax in axes[:, 0]:
        ax.set_ylabel("discounted return-to-go")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(suptitle)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(OUT / f"{fname}.png"); fig.savefig(OUT / f"{fname}.pdf"); plt.close(fig)


grid({q: thetas[i] for q, i in picked.items()}, {q: context(states[i]) for q, i in picked.items()},
     "grid2x2_real", f"Trained ensemble ({K} members, {N} quantiles), greedy action")

# constructed illustration (same as the explainer in the chat; not simulation data)
from scipy.stats import norm
rngc = np.random.default_rng(0)


def mix_quantiles(comps):
    xs = np.linspace(-300, 300, 20001)
    F = sum(w * norm.cdf(xs, mu, sd) for w, mu, sd in comps)
    return np.interp(taus, F, xs)


flat, stair = mix_quantiles([(1, 60, 4)]), mix_quantiles([(0.5, 90, 10), (0.35, 10, 40), (0.15, 50, 20)])
agree, disagree = np.array([-3, -1, 0, 2, 3]), np.array([-35, -15, 0, 20, 35])
make = lambda base, sh: np.array([base + s + rngc.normal(0, 1.0, N) for s in sh])
cons = {"flat_agree": make(flat, agree), "flat_disagree": make(flat, disagree),
        "stair_agree": make(stair, agree), "stair_disagree": make(stair, disagree)}
grid(cons, {q: "constructed example" for q in cons}, "grid2x2_constructed", "Illustration (constructed, not simulation data)")

# ----------------------------------------------------------------------------- 3D steps
th3 = thetas[picked[QUAD3D]]
m3 = th3.mean(axis=0); q3, sa3 = m3.mean(), np.sqrt(np.var(m3))
sa_, se_ = sigmas(th3)
zlim = (th3.min() - 10, th3.max() + 10)
yfront = K + 0.6  # plane of the ensemble mean, in front of the members


def draw3d(ax, step, elev=30, azim=-100):  # view with the mean plane in front of the members
    ax.cla()
    if step >= 3:  # drawn first so that the members stay visible on top
        for i in range(N):
            ax.plot(np.full(K, taus[i]), np.arange(K), th3[:, i], color=C_EPI, lw=1.0, alpha=0.6)
    for k in range(K):
        ax.plot(taus, np.full(N, k), th3[k], color=C_MEM, lw=1.4, marker="o", ms=2.5, alpha=1 if step == 1 else 0.6)
    if step >= 2:
        ax.plot(taus, np.full(N, yfront), m3, color=C_MEAN, lw=3)
        for y, ls in ((q3, "-"), (q3 - sa3, "--"), (q3 + sa3, "--")):
            ax.plot([0, 1], [yfront, yfront], [y, y], color=C_ALE, lw=1.4, ls=ls)
    ax.set_xlim(0, 1); ax.set_ylim(-0.5, yfront + 0.5); ax.set_zlim(*zlim)
    ax.set_xlabel("quantile level $\\hat\\tau$", labelpad=8); ax.set_ylabel("member k", labelpad=8); ax.set_zlabel("return-to-go", labelpad=18)
    ax.set_yticks(list(range(K)) + [yfront]); ax.set_yticklabels([str(s) for s in member_seeds] + ["mean"])
    ax.view_init(elev=elev, azim=azim)
    titles = {1: f"{K} members x {N} quantiles",
              2: f"Mean over members per quantile: $\\sigma_{{ale}}$ = {sa_:.0f}",
              3: f"Disagreement per quantile: $\\sigma_{{epi}}$ = {se_:.0f}"}
    ax.set_title(titles[step])


for step in (1, 2, 3):
    fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection="3d")
    draw3d(ax, step)
    fig.savefig(OUT / f"table3d_step{step}.png"); plt.close(fig)

if ROTATE:
    from matplotlib import animation
    fig = plt.figure(figsize=(9, 7)); ax = fig.add_subplot(projection="3d")
    azims = np.concatenate([np.linspace(-100, -60, 45), np.linspace(-60, -140, 70), np.linspace(-140, -100, 35)])
    anim = animation.FuncAnimation(fig, lambda j: draw3d(ax, 3, azim=azims[j]), frames=len(azims))
    anim.save(OUT / "table3d_rotation.gif", writer=animation.PillowWriter(fps=20))
    if animation.writers.is_available("ffmpeg"):
        anim.save(OUT / "table3d_rotation.mp4", writer=animation.FFMpegWriter(fps=20, bitrate=3000))
    plt.close(fig)

print(f"3D case: {QUAD3D} ({states[picked[QUAD3D]]['set']}), sigma_ale={sa_:.1f}, sigma_epi={se_:.1f}")
print("figures written to", OUT)
