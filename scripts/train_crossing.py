"""Train one QR-DQN agent on the crossing-vessel environment, keeping the best
checkpoint selected by periodic deterministic evaluation on the training
distribution (CLAUDE.md: `EvalCallback best_model_save_path`).

Usage: python scripts/train_crossing.py --seed 0 --steps 200000
Outputs: results/crossing/logs/seed{seed}/{best_model.zip, evaluations.npz, monitor.csv}
         results/crossing/models/qrdqn_final_seed{seed}.zip
"""
import argparse, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import torch as th
from sb3_contrib import QRDQN
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.callbacks import EvalCallback, CheckpointCallback
from gymnasium.wrappers import TransformReward

from vessel_rl.setups import get_setup

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "crossing"  # overridden by --out

HPARAMS = dict(  # identical to the pilot
    learning_rate=5e-4, buffer_size=100_000, learning_starts=2_000, batch_size=64, gamma=0.99,
    train_freq=4, gradient_steps=1, target_update_interval=1_000, exploration_fraction=0.3,
    exploration_initial_eps=1.0, exploration_final_eps=0.05, max_grad_norm=10.0,
    policy_kwargs=dict(net_arch=[64, 64], n_quantiles=32),
)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--steps", type=int, default=200_000)
    p.add_argument("--eval-every", type=int, default=10_000)
    p.add_argument("--collision-penalty", type=float, default=None, help="override GunnerusCrossingEnv.COLLISION_PENALTY")
    p.add_argument("--out", type=str, default=None, help="results directory (default results/crossing)")
    p.add_argument("--checkpoint-every", type=int, default=50_000, help="save a checkpoint every N steps (0 = off)")
    p.add_argument("--setup", default="v1", choices=["v1", "v2", "v3", "v4", "v5"], help="crossing setup (vessel_rl/setups.py)")
    p.add_argument("--prox-coef", type=float, default=None, help="override GunnerusCrossingEnv.C_PROX (proximity penalty)")
    p.add_argument("--reward-scale", type=float, default=1.0,
                   help="diagnostic: multiply the reward the agent learns from by this constant (does not change the "
                        "optimal policy; monitor.csv and evaluation keep the unscaled reward)")
    p.add_argument("--exploration-steps", type=int, default=None,
                   help="decay epsilon over this many decisions regardless of --steps (default: the fraction in "
                        "HPARAMS). 45000 = 0.3 x 150k keeps the v5 schedule when training longer")
    args = p.parse_args()
    th.set_num_threads(1)
    global RES
    if args.out:
        RES = pathlib.Path(args.out) if pathlib.Path(args.out).is_absolute() else ROOT / args.out
    S = get_setup(args.setup)
    GunnerusCrossingEnv, TRAIN_X = S["env"], S["train"]
    if args.collision_penalty is not None:
        GunnerusCrossingEnv.COLLISION_PENALTY = float(args.collision_penalty)
    if args.prox_coef is not None:
        GunnerusCrossingEnv.C_PROX = float(args.prox_coef)
    print(f"setup {args.setup}, collision penalty {GunnerusCrossingEnv.COLLISION_PENALTY}, C_PROX {GunnerusCrossingEnv.C_PROX}, reward scale {args.reward_scale}, output {RES}")

    log_dir = RES / "logs" / f"seed{args.seed}"
    log_dir.mkdir(parents=True, exist_ok=True)
    (RES / "models").mkdir(parents=True, exist_ok=True)

    env = Monitor(GunnerusCrossingEnv(TRAIN_X), str(log_dir / "monitor.csv"), info_keywords=("outcome", "min_dist"))
    if args.reward_scale != 1.0:
        env = TransformReward(env, lambda r: args.reward_scale * r)
    env.reset(seed=args.seed)
    eval_env = Monitor(GunnerusCrossingEnv(TRAIN_X))
    eval_env.reset(seed=10_000 + args.seed)
    cb = EvalCallback(eval_env, n_eval_episodes=10, eval_freq=args.eval_every, log_path=str(log_dir),
                      best_model_save_path=str(log_dir), deterministic=True, verbose=0)

    cbs = [cb]
    if args.checkpoint_every > 0:  # for the epistemic-vs-training-steps test (scripts/epistemic_vs_training.py)
        cbs.append(CheckpointCallback(save_freq=args.checkpoint_every, save_path=str(log_dir), name_prefix="ckpt", verbose=0))

    hp = dict(HPARAMS)
    if args.exploration_steps is not None:
        hp["exploration_fraction"] = args.exploration_steps / args.steps
    print(f"exploration fraction {hp['exploration_fraction']:.4f} (epsilon reaches its final value after "
          f"{hp['exploration_fraction'] * args.steps:.0f} decisions)")
    model = QRDQN("MlpPolicy", env, seed=args.seed, verbose=0, device="cpu", **hp)
    t0 = time.time()
    model.learn(total_timesteps=args.steps, callback=cbs)
    dt = time.time() - t0
    model.save(RES / "models" / f"qrdqn_final_seed{args.seed}")
    print(f"seed {args.seed}: {args.steps} steps in {dt/60:.1f} min ({args.steps/dt:.0f} steps/s); best eval {cb.best_mean_reward:.1f}")


if __name__ == "__main__":
    main()
