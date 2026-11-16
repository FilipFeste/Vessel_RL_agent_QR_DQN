import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from vessel_rl.env import GunnerusPathEnv
from vessel_rl.baseline import LOSPIDController
from vessel_rl.scenarios import TRAIN, Scenario
from vessel_rl.path import wrap

# Straight-ish path heading north, no current, no heading offset
sc = Scenario(path_seed=1, psi0=0.0, Uc=0.0, beta_rel=1.0, sigma=0.0, psi_offset=np.deg2rad(10))
env = GunnerusPathEnv(TRAIN, decision_dt=1.0, path_kwargs=dict(max_turn_deg=0.0))
ctrl = LOSPIDController(env, discretise=False)
obs, info = env.reset(seed=0, options={"scenario": sc})
print("path psi[0..3]:", np.rad2deg(env.path.psi[:3]), "xy[100]:", env.path.xy[100])
print(" t    x      y     psi    psi_d   e     u     v      r     a")
for k in range(120):
    psi_d = ctrl.desired_heading(info)
    a = ctrl.act(info)
    if k % 5 == 0:
        print(f"{info['t']:4.0f} {info['pos'][0]:6.1f} {info['pos'][1]:6.1f} {np.rad2deg(info['psi']):6.1f} {np.rad2deg(psi_d):6.1f} {info['cross_track']:6.1f} {info['nu'][0]:5.2f} {info['nu'][1]:5.2f} {np.rad2deg(info['nu'][2]):6.2f} {a:5.2f}")
    obs, r, term, trunc, info = env.step(int(np.argmin(np.abs(env.ACTION_LEVELS - a))))
    if term or trunc:
        print("done", info.get("outcome"))
        break
