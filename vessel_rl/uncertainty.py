"""Uncertainty decomposition for an ensemble of QR-DQN agents, following
Clements et al. (2019, arXiv:1905.09638) with the ensemble of independently
seeded networks standing in for posterior samples.

For K members and N quantiles, let theta[k, i, a] be member k's i-th quantile
of the return for action a.

* ensemble-mean Q(a)    = mean_k mean_i theta[k, i, a]
* greedy action a*      = argmax_a Q(a)
* aleatoric(a*)         = Var_i( mean_k theta[k, i, a*] )
                          variance over quantiles of the ensemble-mean
                          quantile function (the 'posterior mean' return
                          distribution). Variance of a single member's
                          quantiles would also contain epistemic spread.
* epistemic(a*)         = mean_i Var_k( theta[k, i, a*] )
                          disagreement between members, averaged over
                          quantiles.
Both are reported as standard deviations (sqrt) in return units.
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
        for m in self.models:
            o = th.as_tensor(obs, dtype=th.float32).unsqueeze(0)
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
        # Per-member greedy actions, to report action disagreement as well.
        member_actions = theta.mean(axis=1).argmax(axis=1)
        return dict(
            action=a,
            q=float(q_mean[a]),
            aleatoric_std=np.sqrt(aleatoric),
            epistemic_std=np.sqrt(epistemic),
            action_disagreement=float(np.mean(member_actions != a)),
        )
