"""Launch K independent training runs (different seeds) in parallel processes."""
import argparse, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]

p = argparse.ArgumentParser()
p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
p.add_argument("--steps", type=int, default=150_000)
args = p.parse_args()

procs = []
for s in args.seeds:
    log = open(ROOT / "results" / "logs" / f"train_seed{s}.log", "w")
    procs.append(subprocess.Popen([sys.executable, str(ROOT / "scripts" / "train.py"), "--seed", str(s),
                                   "--steps", str(args.steps)], stdout=log, stderr=subprocess.STDOUT))
t0 = time.time()
for pr in procs:
    pr.wait()
print(f"all {len(procs)} runs finished in {(time.time()-t0)/60:.1f} min, return codes {[pr.returncode for pr in procs]}")
