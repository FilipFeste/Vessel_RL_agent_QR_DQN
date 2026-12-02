"""Launch K independent training runs (different seeds) in parallel processes.

python scripts/train_all.py --script train.py          --seeds 0 1 2 --steps 150000   (pilot)
python scripts/train_all.py --script train_crossing.py --seeds 0 1 2 3 4 --steps 300000 \
       --out results/crossing_r3_p200 --collision-penalty -200                        (crossing)
"""
import argparse, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]

p = argparse.ArgumentParser()
p.add_argument("--script", default="train_crossing.py")
p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
p.add_argument("--steps", type=int, default=200_000)
p.add_argument("--out", default=None, help="crossing only: results directory")
p.add_argument("--collision-penalty", default=None, help="crossing only: collision penalty override")
p.add_argument("--setup", default=None, help="crossing only: v1 or v2")
p.add_argument("--prox-coef", default=None, help="crossing only: proximity penalty coefficient override")
p.add_argument("--reward-scale", default=None, help="crossing only: diagnostic reward scale")
p.add_argument("--exploration-steps", default=None, help="crossing only: epsilon decay length in decisions")
args = p.parse_args()

crossing = "crossing" in args.script
out = ROOT / (args.out or ("results/crossing" if crossing else "results"))
log_dir = out / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
procs = []
for s in args.seeds:
    cmd = [sys.executable, str(ROOT / "scripts" / args.script), "--seed", str(s), "--steps", str(args.steps)]
    if crossing:
        cmd += ["--out", str(out)]
        if args.collision_penalty is not None:
            cmd += ["--collision-penalty", str(args.collision_penalty)]
        if args.setup is not None:
            cmd += ["--setup", args.setup]
        if args.prox_coef is not None:
            cmd += ["--prox-coef", str(args.prox_coef)]
        if args.reward_scale is not None:
            cmd += ["--reward-scale", str(args.reward_scale)]
        if args.exploration_steps is not None:
            cmd += ["--exploration-steps", str(args.exploration_steps)]
    log = open(log_dir / f"train_seed{s}.log", "w")
    procs.append(subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT))
t0 = time.time()
for pr in procs:
    pr.wait()
print(f"all {len(procs)} runs in {out.name} finished in {(time.time()-t0)/60:.1f} min, return codes {[pr.returncode for pr in procs]}")
