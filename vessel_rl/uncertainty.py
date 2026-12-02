"""Uncertainty decomposition for an ensemble of QR-DQN agents, following
Clements et al. (2019, arXiv:1905.09638) with the ensemble of independently
seeded networks standing in for posterior samples.

For K members and N quantiles, let theta[k, i, a] be member k's i-th quantile
of the return for action a.

* ensemble-mean Q(a)    = mean_k mean_i theta[k, i, a]
* greedy action a*      = argmax_a Q(a)
* aleatoric(a*)         = Var_i( mean_k theta[k, i, a*] )
                          variance over quantiles of the ensemble-mean
                          quantile function (Clements eq. for the
                          'posterior-mean' return distribution).
* epistemic(a*)         = mean_i Var_k( theta[k, i, a*] )
                          per-quantile disagreement between members, averaged
                          over quantiles (Clements' definition).
* epistemic_q(a*)       = Var_k( mean_i theta[k, i, a*] )
                          disagreement of the members' Q-values; reported as
                          well because it is the common 'ensemble std of Q'.
All are reported as standard deviations (sqrt) in return units.
"""
from __future__ import annotations

import numpy as np
import torch as th
from sb3_contrib import QRDQN


class QRDQNEnsemble:
    def __init__(self, models: list[QRDQN]):
        assert len(models) >= 2, "need at least two members"
        self.models = models

    @th.no_grad()
    def quantiles(self, obs: np.ndarray) -> np.ndarray:
        """Return theta with shape (K, N, A) for a single observation."""
        out = []
        o = th.as_tensor(obs, dtype=th.float32).unsqueeze(0)
        for m in self.models:
            q = m.policy.quantile_net(o)  # (1, N, A)
            out.append(q.squeeze(0).cpu().numpy())
        return np.stack(out, axis=0)

    def act_and_uncertainty(self, obs: np.ndarray) -> dict:
        theta = self.quantiles(obs)  # (K, N, A)
        q_mean = theta.mean(axis=(0, 1))  # (A,)
        a = int(np.argmax(q_mean))
        th_a = theta[:, :, a]  # (K, N)
        aleatoric = float(np.var(th_a.mean(axis=0)))
        epistemic = float(np.mean(np.var(th_a, axis=0)))
        epistemic_q = float(np.var(th_a.mean(axis=1)))
        member_actions = theta.mean(axis=1).argmax(axis=1)
        return dict(
            action=a,
            q=float(q_mean[a]),
            aleatoric_std=np.sqrt(aleatoric),
            epistemic_std=np.sqrt(epistemic),
            epistemic_q_std=np.sqrt(epistemic_q),
            action_disagreement=float(np.mean(member_actions != a)),
        )


def value_scale_check(models: list[QRDQN], obs_batch: np.ndarray, factor: float = 10.0) -> list[bool]:
    """Sanity filter from the pilot: a member whose mean quantile spread is more
    than `factor` times the median of the others is considered diverged."""
    spreads = []
    with th.no_grad():
        o = th.as_tensor(obs_batch, dtype=th.float32)
        for m in models:
            q = m.policy.quantile_net(o).cpu().numpy()  # (B, N, A)
            spreads.append(float(q.std(axis=1).mean()))
    spreads = np.array(spreads)
    ok = []
    for k, s in enumerate(spreads):
        others = np.delete(spreads, k)
        ok.append(bool(s <= factor * np.median(others)))
    return ok, spreads
