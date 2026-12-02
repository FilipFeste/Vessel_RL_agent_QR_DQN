"""Illustration of the aleatoric/epistemic decomposition (Clements et al.) for the paper.

Two panels, K = 3 ensemble members, N = 32 quantiles:
(a) members agree, but the return distribution is wide (risky, familiar situation)
(b) members disagree on the level, each distribution is narrow (unfamiliar situation)
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = sys.argv[1]
N, K = 32, 3
tau = (2 * np.arange(1, N + 1) - 1) / (2 * N)
rng = np.random.default_rng(3)

# (a) wide, partly bimodal return distribution; members nearly identical
base_a = np.where(tau < 0.2, -60 + 40 * tau, 55 + 25 * (tau - 0.2))
theta_a = np.stack([base_a + rng.normal(0, 2.0, N) for _ in range(K)])
theta_a.sort(axis=1)

# (b) narrow distributions at different levels
levels = [40, 60, 95]
theta_b = np.stack([lv + 8 * (tau - 0.5) + rng.normal(0, 0.8, N) for lv in levels])
theta_b.sort(axis=1)


def decompose(theta):
    ale = np.var(theta.mean(axis=0))          # Var_i of ensemble-mean quantiles
    epi = np.mean(np.var(theta, axis=0))      # mean_i of Var_k
    return np.sqrt(ale), np.sqrt(epi)


plt.rcParams.update({"font.size": 7, "font.family": "serif"})
fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.55), sharey=True)
colors = ["#1f77b4", "#d62728", "#2ca02c"]
for ax, theta, title in zip(axes, [theta_a, theta_b],
                            ["(a) Familiar but risky", "(b) Unfamiliar"]):
    for k in range(K):
        ax.plot(tau, theta[k], color=colors[k], lw=1.0, label=f"member {k+1}")
    ax.plot(tau, theta.mean(axis=0), color="k", lw=1.2, ls="--", label="ensemble mean")
    sa, se = decompose(theta)
    ax.set_title(title, fontsize=7)
    ypos, va = (0.96, "top") if theta is theta_a else (0.04, "bottom")
    ax.text(0.04, ypos, rf"$\sigma_\mathrm{{ale}}={sa:.0f}$" + "\n" + rf"$\sigma_\mathrm{{epi}}={se:.0f}$",
            transform=ax.transAxes, va=va, fontsize=6.5)
    ax.set_xlabel(r"quantile level $\tau$")
    ax.set_xlim(0, 1)
    ax.grid(alpha=0.3, lw=0.4)
axes[0].set_ylabel(r"quantile value $\theta_{k,i}$")
axes[0].legend(fontsize=5.5, loc="lower right", frameon=False)
fig.tight_layout(pad=0.3)
fig.savefig(out, dpi=300)
print(decompose(theta_a), decompose(theta_b))
