"""Feasibility check: can a scripted controller (LOS-PID + hard-starboard
when the predicted CPA is inside 1.5 R_SAFE) avoid the crossing target at all
within the environment's limits? Not a baseline for the paper, only a sanity
check of the task design."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from vessel_rl.env_crossing import GunnerusCrossingEnv
from vessel_rl.baseline import LOSPIDController
from vessel_rl.scenarios_crossing import TEST_ALE, EPI_SPEEDS


def cpa(env, info):
    eta, nu = env.vessel.get_eta(), env.vessel.get_nu()
    c, s = np.cos(eta[2]), np.sin(eta[2])
    v_own = np.array([c * nu[0] - s * nu[1], s * nu[0] + c * nu[1]])
    dp = env.target.pos - eta[:2]
    dv = env.target.velocity - v_own
    t = -dp @ dv / max(dv @ dv, 1e-6)
    return t, float(np.linalg.norm(dp + dv * max(t, 0.0)))


def run(dist, n=20, margin=1.5, t_horizon=80.0):
    env = GunnerusCrossingEnv(dist)
    ctrl = LOSPIDController(env)
    rng = np.random.default_rng(5)
    outs, errs = [], []
    for k in range(n):
        sc = dist.sample(rng)
        obs, info = env.reset(seed=900 + k, options={"scenario": sc})
        ctrl.reset()
        done = False
        while not done:
            a = ctrl.act(info)
            if env.target is not None:
                t, d = cpa(env, info)
                if 0 < t < t_horizon and d < margin * env.R_SAFE:
                    a = len(env.ACTION_LEVELS) - 1  # hard starboard
            obs, r, term, trunc, info = env.step(a)
            errs.append(abs(info["cross_track"]))
            done = term or trunc
        outs.append(info.get("outcome"))
    return outs.count("collision") / n, outs.count("success") / n, np.mean(errs)


for name, d in [("test_ale", TEST_ALE), ("epi_speed5", EPI_SPEEDS["epi_speed5"]), ("epi_speed10", EPI_SPEEDS["epi_speed10"])]:
    c, s, e = run(d)
    print(f"{name:12s}: collision={c:.2f} success={s:.2f} mean|e|={e:.1f}")
