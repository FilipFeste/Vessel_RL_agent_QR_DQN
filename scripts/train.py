"""Train one QR-DQN agent (sb3-contrib) on the training scenario distribution.

Usage: python scripts/train.py --seed 0 --steps 150000
Outputs: results/models/qrdqn_seed{seed}.zip, results/logs/seed{seed}/monitor.csv
"""
import argparse, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
import torch as th
from sb3_contrib import QRDQN
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.callbacks import EvalCallback

from vessel_rl.env import GunnerusPathEnv
from vessel_rl.scenarios import TRAIN

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Hyper-parameters: close to sb3 defaults for QR-DQN, with a smaller network and
# fewer quantiles because the observation is 10-dimensional and CPU-only.
HPARAMS = dict(
    learning_rate=5e-4,
    buffer_size=100_000,
    learning_starts=2_000,
    batch_size=64,
    gamma=0.99,
    train_freq=4,
    gradient_steps=1,
    target_update_interval=1_000,
    exploration_fraction=0.3,
    exploration_initial_eps=1.0,
    exploration_final_eps=0.05,
    max_grad_norm=10.0,
    policy_kwargs=dict(net_arch=[64, 64], n_quantiles=32),
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--steps", type=int, default=150_000)
    p.add_argument("--eval-every", type=int, default=10_000)
    args = p.parse_args()

    th.set_num_threads(1)
    log_dir = ROOT / "results" / "logs" / f"seed{args.seed}"
    log_dir.mkdir(parents=True, exist_ok=True)
    model_dir = ROOT / "results" / "models"
    model_dir.mkdir(parents=True, exist_ok=True)

    env = Monitor(GunnerusPathEnv(TRAIN), str(log_dir / "monitor.csv"), info_keywords=("outcome",))
    env.reset(seed=args.seed)
    eval_env = Monitor(GunnerusPathEnv(TRAIN))
    eval_env.reset(seed=10_000 + args.seed)
    cb = EvalCallback(eval_env, n_eval_episodes=5, eval_freq=args.eval_every, log_path=str(log_dir),
                      best_model_save_path=None, deterministic=True, verbose=0)

    model = QRDQN("MlpPolicy", env, seed=args.seed, verbose=0, device="cpu", **HPARAMS)
    t0 = time.time()
    model.learn(total_timesteps=args.steps, callback=cb, log_interval=50)
    dt = time.time() - t0
    model.save(model_dir / f"qrdqn_seed{args.seed}")
    print(f"seed {args.seed}: {args.steps} steps in {dt/60:.1f} min ({args.steps/dt:.0f} steps/s)")


if __name__ == "__main__":
    main()
