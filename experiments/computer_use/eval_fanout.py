"""在 fanout 数据上评「同屏多目标」的跟随率（按组切分，同屏不跨训练/评测）。

用法：
    python experiments/computer_use/eval_fanout.py --ckpt <pth> --head patch --res 448 \
        --data artifacts/computer_use_inloop/fanout/<ts>/demo.json
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "mio"), str(ROOT / "experiments" / "computer_use")]
from mio_argus import get_image_processor, get_tokenizer  # noqa: E402


def load_model(ckpt, head, device):
    if head == "patch":
        from grid_model import PatchModel
        m = PatchModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    elif head == "patchmlp":
        from grid_model import PatchModelMLP
        m = PatchModelMLP(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    elif head == "grid":
        from grid_model import GridModel
        m = GridModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    else:
        from mio_argus import ComputerUseModelV3
        m = ComputerUseModelV3(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    st = torch.load(ckpt, map_location=device)
    m.load_state_dict(st.get("model", st), strict=False)
    return m.eval()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--head", default="patch", choices=["patch", "patchmlp", "grid", "v3"])
    ap.add_argument("--res", type=int, default=448)
    ap.add_argument("--data", required=True)
    ap.add_argument("--val-ratio", type=float, default=0.25)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--tol", type=float, default=0.01, help="归一化容差（0.01≈26px）")
    ap.add_argument("--split", default="val", choices=["val", "all"])
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    rows = json.loads(Path(args.data).read_text(encoding="utf-8"))
    for r in rows:
        r["_task"] = str(r["id"]).split(":")[0]
    tasks = sorted({r["_task"] for r in rows})
    rng = np.random.RandomState(args.seed)
    rng.shuffle(tasks)
    n_val = max(1, int(round(len(tasks) * args.val_ratio)))
    val_tasks = set(tasks[:n_val])
    use = rows if args.split == "all" else [r for r in rows if r["_task"] in val_tasks]

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = load_model(args.ckpt, args.head, device)
    tok, proc = get_tokenizer(), get_image_processor()

    hits, dists, per_group = 0, [], {}
    cache = {}
    for r in use:
        p = Path(r["screenshot"])
        key = str(p)
        if key not in cache:
            cache[key] = Image.open(p).convert("RGB").resize((args.res, args.res))
        px = proc(images=cache[key], return_tensors="pt", do_resize=False)["pixel_values"].to(device)
        enc = tok(r["instruction"], return_tensors="pt", truncation=True, max_length=64,
                  padding="max_length")
        with torch.no_grad():
            out = model(px, enc["input_ids"].to(device), enc["attention_mask"].to(device))
        c = out["coord_pred"][0].float().cpu().numpy()
        W, H = r["screen"]
        gx, gy = float(c[0]), float(c[1])
        tx, ty = r["params"]["x"] / W, r["params"]["y"] / H
        d = ((gx - tx) ** 2 + (gy - ty) ** 2) ** 0.5
        dists.append(d)
        ok = d <= args.tol
        hits += int(ok)
        g = per_group.setdefault(r["_task"], [0, 0])
        g[0] += int(ok); g[1] += 1

    n = len(use)
    res = {"ckpt": args.ckpt, "n": n, "val_groups": sorted(val_tasks),
           "hit_rate": hits / max(n, 1), "median_dist_norm": float(np.median(dists)) if dists else None,
           "median_dist_px": float(np.median(dists)) * 2560 if dists else None,
           "per_group": {k: {"hit": v[0], "n": v[1]} for k, v in per_group.items()}}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
