"""M102: re-measure the wide line under --deterministic 1 for seeds 1, 2, 3 (train + eval each).

    python experiments/computer_use/run_deterministic_wide.py --seeds 1,2,3

Writes results/computer_use/m102_wide_det_s{seed}.json for each eval and prints a summary table.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
PY = str(ROOT / "artifacts/audit_env/Scripts/python.exe")
TRAIN = str(ROOT / "experiments/computer_use/finetune_florence_tk.py")


def run(cmd):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT))
    return r.returncode, time.time() - t0, (r.stdout or "")[-400:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1,2,3")
    ap.add_argument("--epochs", type=int, default=20)
    args = ap.parse_args()

    for seed in [int(s) for s in args.seeds.split(",")]:
        work = f"artifacts/computer_use_inloop/florence_tk_wide2_det_s{seed}"
        out_eval = f"results/computer_use/m102_wide_det_s{seed}.json"
        rc, secs, tail = run([PY, TRAIN, "--mode", "train", "--dataset", "tk_wide2",
                              "--crop", "161,227,1072,508", "--crop-follow",
                              "--seed", str(seed), "--epochs", str(args.epochs),
                              "--deterministic", "1", "--work", work])
        print(f"seed {seed} train: rc={rc} {secs/60:.1f} min")
        if rc != 0:
            print(tail)
            continue
        rc2, secs2, tail2 = run([PY, TRAIN, "--mode", "eval", "--dataset", "eval_wide2",
                                 "--crop", "161,227,1072,508", "--crop-follow",
                                 "--eval-ckpt", f"{work}/student.pth", "--out", out_eval])
        if rc2 == 0 and Path(out_eval).exists():
            d = json.loads(Path(out_eval).read_text(encoding="utf-8"))
            print(f"  eval: hit={d['hit_rate']:.3f} n={d['n']} ({secs2/60:.1f} min)")
        else:
            print(f"  eval rc={rc2}")
            print(tail2[-300:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
