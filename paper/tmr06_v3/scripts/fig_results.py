"""Paper figures 2 and 3 from the evaluation outputs (no new simulation).

Run from the repository root:
    python paper/tmr06_v3/scripts/fig_results.py

Inputs (written by scripts/evaluate_crossing.py):
    results/crossing_v5_evalrepro/test1_bins.json      main ensemble (seeds 0-4), test-1 bins
    results/crossing_v5_B_evalrepro/test1_bins.json    replication ensemble (seeds 5-9)
    results/crossing_v5/performance.csv                main ensemble, test 3 and baselines
    results/crossing_v5_B/performance.csv              replication ensemble, test 3
Outputs:
    paper/tmr06_v3/figures/fig_encounter.pdf   (Fig. 2)
    paper/tmr06_v3/figures/fig_speed.pdf       (Fig. 3)

Encoding: colour = uncertainty measure, line style = ensemble (solid main, dashed replication).
"""
import csv, json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parents[1] / "figures"
C_EPI, C_EQN, C_ALE = "#2a78d6", "#eb6834", "#1baf7a"   # categorical slots 1-3, fixed order
INK, MUTED = "#333333", "#8a8a8a"

plt.rcParams.update({"font.size": 7, "font.family": "serif", "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "lines.linewidth": 1.2,
                     "legend.frameon": False, "legend.fontsize": 6})


def load_bins(d):
    return json.load(open(ROOT / d / "test1_bins.json"))


def load_perf(d):
    return list(csv.DictReader(open(ROOT / d / "performance.csv")))


def row(rows, s, policy="QR-DQN ensemble"):
    return [r for r in rows if r["set"] == s and r["policy"] == policy][0]


def arr(v):
    return np.array([np.nan if x is None else x for x in v], dtype=float)


# ---------------------------------------------------------------- Fig. 2: uncertainty along the encounter
A, B = load_bins("results/crossing_v5_evalrepro"), load_bins("results/crossing_v5_B_evalrepro")
t = np.array(A["centers"])
fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.7), sharey=True)
for ax, k, c, title in zip(axes, ("ale", "epi"), (C_ALE, C_EPI),
                           (r"(a) aleatoric $\sigma_\mathrm{ale}$", r"(b) epistemic $\sigma_\mathrm{epi}$")):
    m, sd = arr(A[f"{k}_mean"]), arr(A[f"{k}_sd"])
    ax.fill_between(t, m - sd, m + sd, color=c, alpha=0.18, lw=0)
    ax.plot(t, m, color=c, ls="-", marker="o", ms=2.2, label="main (seeds 0-4)")
    ax.plot(t, arr(B[f"{k}_mean"]), color=c, ls="--", label="replication (5-9)")
    ax.axhline(A["ref"][k], color=MUTED, ls=":", lw=1.0, label="main, no target")
    ax.axvline(0, color=INK, lw=0.4)
    ax.set_title(title, fontsize=7, pad=2)
    ax.set_xlabel("time relative to CPA [s]")
    ax.set_xlim(-120, 120); ax.set_ylim(0, 80)
    ax.grid(alpha=0.25, lw=0.4)
axes[0].set_ylabel("std of return")
axes[0].legend(loc="upper right", handlelength=2.2)
fig.tight_layout(pad=0.3, w_pad=0.6)
fig.savefig(OUT / "fig_encounter.pdf"); fig.savefig(OUT / "fig_encounter.png", dpi=300)

# ---------------------------------------------------------------- Fig. 3: target speed with fixed intention
PA, PB = load_perf("results/crossing_v5"), load_perf("results/crossing_v5_B")
v = [2, 3, 4, 5, 6, 8, 10]
get = lambda rows, key, pol="QR-DQN ensemble": [float(row(rows, f"epi_speed{s}", pol)[key]) for s in v]
fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.7))
ax = axes[0]
ax.axvspan(2, 5, color=MUTED, alpha=0.15, lw=0)
ax.plot(v, get(PA, "epi"), color=C_EPI, marker="s", ms=2.5, label=r"$\sigma_\mathrm{epi}$ (5)")
ax.plot(v, get(PA, "epiq"), color=C_EQN, marker="D", ms=2.2, label="EQN measure")
ax.plot(v, get(PA, "ale"), color=C_ALE, marker="o", ms=2.5, label=r"$\sigma_\mathrm{ale}$ (4)")
ax.plot(v, get(PB, "epi"), color=C_EPI, ls="--")
ax.plot(v, get(PB, "ale"), color=C_ALE, ls="--")
ax.set_ylim(0, 80); ax.set_ylabel("std of return, episode mean")
ax.set_title("(a) uncertainty", fontsize=7, pad=2)
ax.legend(loc="upper left", handlelength=1.8)
ax = axes[1]
ax.axvspan(2, 5, color=MUTED, alpha=0.15, lw=0)
ax.plot(v, get(PA, "collision"), color=INK, marker="x", ms=3, label="main")
ax.plot(v, get(PB, "collision"), color=INK, ls="--", label="replication")
ax.plot(v, get(PA, "collision", "LOS-PID"), color=MUTED, ls=":", marker="x", ms=3, label="LOS, no avoidance")
ax.set_ylim(-0.02, 1.02); ax.set_ylabel("collision rate")
ax.set_title("(b) collisions", fontsize=7, pad=2)
ax.legend(loc="center right", handlelength=2.2)
for ax in axes:
    ax.set_xlabel("target speed [m/s]"); ax.set_xticks(v); ax.grid(alpha=0.25, lw=0.4)
fig.tight_layout(pad=0.3, w_pad=0.6)
fig.savefig(OUT / "fig_speed.pdf"); fig.savefig(OUT / "fig_speed.png", dpi=300)
print("wrote", OUT / "fig_encounter.pdf", OUT / "fig_speed.pdf")
