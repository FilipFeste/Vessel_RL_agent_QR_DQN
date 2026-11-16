"""Check LOS-PID on the training distribution for a few gain/look-ahead
settings (decision interval 1 s, discretised actions as for the agent)."""
import sys, pathlib, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from vessel_rl.env import GunnerusPathEnv
from vessel_rl.baseline import LOSPIDController, run_baseline_episode
from vessel_rl.scenarios import TRAIN

def evaluate(decision_dt, discretise, Kp, Kd, delta, n=6):
    env = GunnerusPathEnv(TRAIN, decision_dt=decision_dt)
    ctrl = LOSPIDController(env, lookahead=delta, Kp=Kp, Kd=Kd, discretise=discretise)
    rs = [run_baseline_episode(env, ctrl, seed=200 + k) for k in range(n)]
    succ = np.mean([r["outcome"] == "success" for r in rs])
    return succ, np.mean([r["mean_abs_e"] for r in rs]), np.mean([r["ret"] for r in rs])

print("dt   disc   Kp      Kd      delta | succ  mean|e|  ret")
for dt, disc in [(0.1, False), (1.0, False), (1.0, True)]:
    s, e, r = evaluate(dt, disc, 2.2e6, 1.8e7, 100.0)
    print(f"{dt:3.1f}  {str(disc):5s}  2.2e6   1.8e7   100   | {s:.2f}  {e:6.1f}  {r:7.1f}")
print("--- sweep at dt=1.0, discretised ---")
for Kp, Kd, delta in itertools.product([1e6, 2.2e6, 4e6], [1e7, 1.8e7, 3e7], [60.0, 100.0, 150.0]):
    s, e, r = evaluate(1.0, True, Kp, Kd, delta)
    print(f"1.0  True   {Kp:.1e}  {Kd:.1e}  {delta:4.0f} | {s:.2f}  {e:6.1f}  {r:7.1f}")
