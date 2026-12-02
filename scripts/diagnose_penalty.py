"""Diagnostic: does the collision penalty reach what the agent learns?

For each run directory (name:penalty:reward_scale) and seed, loads the final model and reports
- collision rate during training (monitor.csv, last 100k steps),
- collision rate and mean |e| on the hidden-intention test set (deterministic, N episodes),
- predicted Q (mean of quantiles, converted back to unscaled reward units) one step before
  a collision, against the actual discounted return from that step.

python scripts/diagnose_penalty.py crossing_round2:-50:1 crossing_r3_p200:-200:1 run:penalty:scale[:c_prox] ...
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, torch as th
from sb3_contrib import QRDQN
from vessel_rl.setups import get_setup
SETUP = get_setup(__import__("os").environ.get("SETUP", "v1"))
GunnerusCrossingEnv, TEST_ALE = SETUP["env"], SETUP["test_ale"]

ROOT = pathlib.Path(__file__).resolve().parents[1]
N = 30
GAMMA = 0.99

print("| run | seed | train collision (last 100k) | test collision | mean abs e [m] | Q 1 s before collision | actual return |")
print("|---|---|---|---|---|---|---|")
for spec in sys.argv[1:]:
    parts = spec.split(":"); name, pen, scale = parts[0], float(parts[1]), float(parts[2])
    GunnerusCrossingEnv.COLLISION_PENALTY = pen
    GunnerusCrossingEnv.C_PROX = float(parts[3]) if len(parts) > 3 else 0.2
    for mp in sorted((ROOT / "results" / name / "models").glob("qrdqn_final_seed*.zip")):
        seed = int(mp.stem.split("seed")[1])
        df = pd.read_csv(ROOT / "results" / name / "logs" / f"seed{seed}" / "monitor.csv", skiprows=1)
        T = df.l.cumsum()
        tr_col = (df.outcome[T > T.iloc[-1] - 100_000] == "collision").mean()
        m = QRDQN.load(mp, device="cpu")
        env = GunnerusCrossingEnv(TEST_ALE)
        cols, es, qpre, gpre = [], [], [], []
        for ep in range(N):
            o, _ = env.reset(seed=500 + ep); done = False; qs, rs = [], []
            while not done:
                with th.no_grad():
                    q = m.policy.quantile_net(th.as_tensor(o[None], dtype=th.float32))[0].numpy() / scale
                a = int(q.mean(0).argmax()); qs.append(q[:, a].mean())
                o, r, te, trn, info = env.step(a); rs.append(r); es.append(abs(info["cross_track"])); done = te or trn
            c = info.get("outcome") == "collision"; cols.append(c)
            if c:
                qpre.append(qs[-1]); gpre.append(rs[-1])
        qp = f"{np.mean(qpre):.1f}" if qpre else "-"
        gp = f"{np.mean(gpre):.1f}" if gpre else "-"
        print(f"| {name} | {seed} | {tr_col:.2f} | {np.mean(cols):.2f} | {np.mean(es):.1f} | {qp} | {gp} |", flush=True)
