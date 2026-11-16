"""Phase 3/4: validate the environment with gymnasium's check_env, time it,
and run the LOS-PID baseline on a few scenarios with trajectory plots."""
import sys, time, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gymnasium.utils.env_checker import check_env

from vessel_rl.env import GunnerusPathEnv
from vessel_rl.baseline import LOSPIDController, run_baseline_episode
from vessel_rl.scenarios import TRAIN, TEST_MATRIX

OUT = pathlib.Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(exist_ok=True)

env = GunnerusPathEnv(TRAIN)
check_env(env, skip_render_check=True)
print("check_env OK")

# Timing with random actions
obs, _ = env.reset(seed=0)
t0 = time.perf_counter()
n = 0
for _ in range(1000):
    obs, r, term, trunc, info = env.step(env.action_space.sample())
    n += 1
    if term or trunc:
        env.reset()
print(f"env decisions/s (random policy): {n / (time.perf_counter() - t0):.0f}")

# Random policy statistics
outs = []
for ep in range(5):
    env.reset(seed=100 + ep)
    done, tot = False, 0.0
    while not done:
        _, r, term, trunc, info = env.step(env.action_space.sample())
        tot += r
        done = term or trunc
    outs.append((tot, info.get("outcome"), env.step_count))
print("random policy episodes (return, outcome, steps):", outs)

# Baseline on train distribution
ctrl = LOSPIDController(env)
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
res = []
for k, ax in enumerate(axes.ravel()):
    r = run_baseline_episode(env, ctrl, seed=200 + k)
    res.append(r)
    env.plot(ax=ax, label="LOS-PID")
    ax.set_title(ax.get_title() + f"\nret={r['ret']:.1f}, {r['outcome']}, mean|e|={r['mean_abs_e']:.1f} m")
fig.tight_layout()
fig.savefig(OUT / "baseline_train_trajectories.png", dpi=120)
print("baseline (train dist):")
for r in res:
    print("  ", r)

# Baseline on the test matrix
print("baseline on test matrix (10 episodes each):")
for name, dist in TEST_MATRIX.items():
    env_t = GunnerusPathEnv(dist)
    ctrl_t = LOSPIDController(env_t)
    rs = [run_baseline_episode(env_t, ctrl_t, seed=1000 + k) for k in range(10)]
    succ = np.mean([r["outcome"] == "success" for r in rs])
    print(f"  {name}: success={succ:.2f}, ret={np.mean([r['ret'] for r in rs]):.1f}, mean|e|={np.mean([r['mean_abs_e'] for r in rs]):.2f} m")
