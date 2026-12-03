"""patch 头的四项诊断（一次跑完）：命中率 / 中位误差 / cell 命中率 / 残差饱和度。

把之前写在临时脚本里的三套探针合成一个可复用仪器，M1-d 之后直接跑。

用法：
    python experiments/computer_use/eval_patch_head.py \
        --ckpt artifacts/checkpoints/inloop_m1b_btn120.pth --data results/computer_use/m1b_train.json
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
from grid_model import PatchModel, SpatialCoordHead  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--res", type=int, default=448)
    ap.add_argument("--head", default="patch", choices=["patch", "patchmlp"])
    ap.add_argument("--tol", type=float, default=0.01)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if args.head == "patchmlp":
        from grid_model import PatchModelMLP
        m = PatchModelMLP(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(dev)
    else:
        m = PatchModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(dev)
    m.load_state_dict(torch.load(args.ckpt, map_location=dev), strict=False)
    m.eval()
    tok, proc = get_tokenizer(), get_image_processor()

    buf = {}
    m.coord_head.res.register_forward_hook(lambda mod, i, o: buf.__setitem__("res", o.detach()))

    rows = json.load(open(args.data, encoding="utf-8"))
    if args.limit:
        rows = rows[:args.limit]

    cache, err, sat, cell_ok, coarse_err = {}, [], [], [], []
    for r in rows:
        p = Path(r["screenshot"])
        if p not in cache:
            cache[p] = Image.open(p).convert("RGB").resize((args.res, args.res))
        px = proc(images=cache[p], return_tensors="pt", do_resize=False)["pixel_values"].to(dev)
        enc = tok(r["instruction"], return_tensors="pt", truncation=True, max_length=64,
                  padding="max_length")
        with torch.no_grad():
            vis = m.vit(pixel_values=px, interpolate_pos_encoding=True).last_hidden_state
            txt = m.gpt2(input_ids=enc["input_ids"].to(dev),
                         attention_mask=enc["attention_mask"].to(dev)).last_hidden_state
            fused = m.fusion(txt, vis)
            seq = int(enc["attention_mask"].sum().item()) - 1
            ctx = m.out_proj(fused[0, seq]).unsqueeze(0)
            _, coord, attn = m.coord_head(vis[:, 1:], ctx)
        centers, g = SpatialCoordHead.token_centers(vis.size(1) - 1, dev, torch.float32)
        a = attn.reshape(-1)
        coarse = (a @ centers).float().cpu().numpy()
        final = coord[0].float().cpu().numpy()

        W, H = r["screen"]
        t = np.array([r["params"]["x"] / W, r["params"]["y"] / H])
        err.append(float(np.linalg.norm(final - t)))
        coarse_err.append(float(np.linalg.norm(coarse - t)))
        sat.append(float(np.abs(buf["res"][0].float().cpu().numpy()).max()))
        ci = int(a.argmax())
        cell_ok.append(float(np.linalg.norm(centers[ci].cpu().numpy() - t) < 0.5 / g))

    e = np.array(err)
    out = {"ckpt": args.ckpt, "n": len(rows), "tol": args.tol,
           "hit_rate": float((e <= args.tol).mean()),
           "median_err": float(np.median(e)),
           "median_err_px": float(np.median(e) * 2560),
           "coarse_median_err": float(np.median(coarse_err)),
           "cell_accuracy": float(np.mean(cell_ok)),
           "residual_saturation": float(np.mean(np.array(sat) > 0.9))}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[out] {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
