"""Validate the crossing environment: check_env, geometry sanity (do the ships
actually meet when nobody avoids?), baseline collision rate, example plots."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gymnasium.utils.env_checker import check_env

from vessel_rl.env_crossing import GunnerusCrossingEnv
from vessel_rl.baseline import LOSPIDController, run_baseline_episode
from vessel_rl.scenarios_crossing import TRAIN_X, TEST_ALE, TEST_NO_TARGET, EPI_SPEEDS

OUT = pathlib.Path(__file__).resolve().parents[1] / "results" / "crossing"
OUT.mkdir(parents=True, exist_ok=True)

env = GunnerusCrossingEnv(TRAIN_X)
check_env(env, skip_render_check=True)
print("check_env OK")

# Baseline (ignores the target): collision rate tells whether the geometry works
for name, dist in [("train", TRAIN_X), ("test_ale", TEST_ALE), ("no_target", TEST_NO_TARGET), ("epi_speed5", EPI_SPEEDS["epi_speed5"]), ("epi_speed10", EPI_SPEEDS["epi_speed10"])]:
    e = GunnerusCrossingEnv(dist)
    ctrl = LOSPIDController(e)
    rs = [run_baseline_episode(e, ctrl, seed=300 + k) for k in range(30)]
    outs = [r["outcome"] for r in rs]
    md = [e.min_dist for _ in [0]]
    print(f"baseline on {name:12s}: collision={outs.count('collision')/30:.2f} success={outs.count('success')/30:.2f} "
          f"ret={np.mean([r['ret'] for r in rs]):6.1f} mean|e|={np.mean([r['mean_abs_e'] for r in rs]):.1f}")

# Example plots of the baseline with targets
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
e = GunnerusCrossingEnv(TEST_ALE)
ctrl = LOSPIDController(e)
for k, ax in enumerate(axes.ravel()):
    r = run_baseline_episode(e, ctrl, seed=400 + k)
    e.plot(ax=ax, label="LOS-PID")
    ax.set_title(ax.get_title() + f" | {r['outcome']}")
fig.tight_layout()
fig.savefig(OUT / "baseline_crossing_examples.png", dpi=120)
print("saved", OUT / "baseline_crossing_examples.png")
