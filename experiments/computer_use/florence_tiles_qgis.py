"""M2-v2: QGIS grounding for the 232M Florence-2 student, with tiled inputs.

Why tiles: QGIS button text is ~20 px on a 2560x1440 screen; the stored screenshots are
already 1536x864 and Florence resizes to 768, so text lands at ~6 px. Feeding a GxG tile
(768x432 of the stored image) at 768 input magnifies text ~2x instead.

Train: one example per row, using the tile that contains the target; the label box is
re-expressed relative to that tile.
Eval: run all tiles, keep the one with the highest mean token log-prob, map its centre
back to screen coordinates.

Prereg: results/paper/M2V2_PREREG.md   (>=30% @26px usable | <20% not usable)
"""
import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from finetune_florence_tk import TASK, first_box, phrase_of  # noqa: E402

MODEL = "microsoft/Florence-2-base"
BIN = 1000
TRAIN_JSON = ROOT / "results/computer_use/m1d_train.json"
VAL_JSON = ROOT / "results/computer_use/m1d_val_frozen.json"   # pinned: the working copy gets re-IDed
VAL_FALLBACK = ROOT / "results/computer_use/m1d_val.json"
WORK = ROOT / "artifacts/computer_use_inloop/florence_qgis_tiles"
RESULT = ROOT / "results/computer_use/m2v2_tiles.json"


def box_of(row):
    """Rect in screen coords as [x, y, w, h].

    The historical m1d_train.json mixes two rect encodings: most rows store [x, y, w, h]
    but 146/1102 (all `fan_menubar`/`fanout_menu` rows) store [x1, y1, x2, y2].
    Treating the latter as [x, y, w, h] displaced the training label hundreds of px from the
    recorded click point. Pick the encoding whose centre is closer to params (the actual click
    point); all 331 rect-bearing rows have a consistent centre under one of the two schemas.
    """
    rect = row["meta"].get("rect")
    p = row["params"]
    if rect:
        x, y, a, b = rect
        d_xywh = abs(x + a / 2.0 - p["x"]) + abs(y + b / 2.0 - p["y"])
        d_xyxy = abs((x + a) / 2.0 - p["x"]) + abs((y + b) / 2.0 - p["y"])
        if d_xyxy < d_xywh:
            return [x, y, a - x, b - y]
        return rect
    return [p["x"] - 60, p["y"] - 12, 120, 24]


def tiles_of(W, H, g):
    tw, th = W // g, H // g
    out = []
    for r in range(g):
        for c in range(g):
            out.append((c * tw, r * th, tw, th))
    return out


def tile_for_point(W, H, g, x, y):
    tw, th = W // g, H // g
    c = min(g - 1, max(0, int(x // tw)))
    r = min(g - 1, max(0, int(y // th)))
    return (c * tw, r * th, tw, th)


def quant(v, size):
    return max(0, min(BIN - 1, int(round(v / size * BIN))))


def label_for(row, tile, img_w, img_h):
    """Rect (screen space) -> loc tokens inside the tile (tile spans the stored image)."""
    sx, sy = row["screen"]
    kx, ky = img_w / sx, img_h / sy          # screen -> stored image scale
    x, y, w, h = box_of(row)
    x0, y0, tw, th = tile
    x1 = x * kx - x0
    y1 = y * ky - y0
    x2 = (x + w) * kx - x0
    y2 = (y + h) * ky - y0
    return ("<loc_%d><loc_%d><loc_%d><loc_%d>"
            % (quant(x1, tw), quant(y1, th), quant(x2, tw), quant(y2, th)))


def build_example(proc, row, g):
    from PIL import Image
    img = Image.open(row["screenshot"]).convert("RGB")
    W, H = img.size
    tx = row["params"]["x"] * W / row["screen"][0]
    ty = row["params"]["y"] * H / row["screen"][1]
    tile = tile_for_point(W, H, g, min(tx, W - 1), min(ty, H - 1))
    crop = img.crop((tile[0], tile[1], tile[0] + tile[2], tile[1] + tile[3]))
    inputs = proc(text=TASK + phrase_of(row["instruction"]) + " button", images=crop,
                  return_tensors="pt")
    labels = proc.tokenizer(label_for(row, tile, W, H), return_tensors="pt",
                            add_special_tokens=False).input_ids
    return inputs, labels


def eval_row(model, proc, row, g):
    import torch
    from PIL import Image
    img = Image.open(row["screenshot"]).convert("RGB")
    W, H = img.size
    prompt = TASK + phrase_of(row["instruction"]) + " button"
    best = None
    for tile in tiles_of(W, H, g):
        crop = img.crop((tile[0], tile[1], tile[0] + tile[2], tile[1] + tile[3]))
        inputs = proc(text=prompt, images=crop, return_tensors="pt").to("cuda")
        with torch.no_grad():
            out = model.generate(input_ids=inputs["input_ids"],
                                 pixel_values=inputs["pixel_values"],
                                 max_new_tokens=24, num_beams=1, do_sample=False,
                                 output_scores=True, return_dict_in_generate=True)
        seq = out.sequences
        txt = proc.batch_decode(seq, skip_special_tokens=False)[0]
        b = first_box(txt)
        if b is None:
            continue
        scores = torch.stack(out.scores).float()                 # (steps, 1, vocab)
        ids = seq[0, -len(out.scores):]
        lp = torch.log_softmax(scores[:, 0, :], dim=-1)
        sc = float(lp[torch.arange(len(ids)), ids].mean())
        if best is None or sc > best[0]:
            best = (sc, tile, b)
    if best is None:
        return None
    _, (x0, y0, tw, th), b = best
    cx = x0 + (b[0] + b[2]) / 2 / BIN * tw
    cy = y0 + (b[1] + b[3]) / 2 / BIN * th
    sx, sy = row["screen"]
    return cx * sx / W, cy * sy / H


def target_visible(row):
    """False when the target rect is flat in the pre-action screenshot (17.7% of m1d_val)."""
    from PIL import Image
    import numpy as np
    img = Image.open(row["screenshot"]).convert("RGB")
    W, H = img.size
    rect = box_of(row)
    kx, ky = W / 2560, H / 1440
    x1, y1 = max(0, int(rect[0] * kx)), max(0, int(rect[1] * ky))
    x2, y2 = min(W, int((rect[0] + rect[2]) * kx) + 1), min(H, int((rect[1] + rect[3]) * ky) + 1)
    if x2 - x1 < 3 or y2 - y1 < 3:
        return False
    a = np.asarray(img.crop((x1, y1, x2, y2))).astype(np.float32)
    return float(a.std()) > 12


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="train", choices=["train", "eval", "dry"])
    ap.add_argument("--tiles", type=int, default=3)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--accum", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--val-limit", type=int, default=0)
    ap.add_argument("--train-json", default=str(TRAIN_JSON))
    ap.add_argument("--val-json", default=str(VAL_JSON if VAL_JSON.exists() else VAL_FALLBACK))
    ap.add_argument("--work", default=str(WORK))
    ap.add_argument("--self-check", type=int, default=0)
    args = ap.parse_args()

    import numpy as np
    import torch
    from torch.optim import AdamW
    from transformers import AutoModelForCausalLM, AutoProcessor

    train = json.load(open(args.train_json, encoding="utf-8"))
    val_path = Path(args.val_json)
    val = json.load(open(val_path, encoding="utf-8"))
    print(f"[val] {val_path.name}", flush=True)
    if args.limit:
        train, val = train[:args.limit], val[:args.limit]
    if args.val_limit:
        val = val[:args.val_limit]
    print(f"[data] train={len(train)} val={len(val)} tiles={args.tiles}x{args.tiles}", flush=True)

    model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True,
                                                torch_dtype=torch.float32)
    proc = AutoProcessor.from_pretrained(MODEL, trust_remote_code=True)
    model.to("cuda")
    work_dir = Path(args.work)
    ck = work_dir / "student.pth"

    if args.mode == "dry":
        from PIL import Image
        model.eval()
        for row in train[:3]:
            inputs, labels = build_example(proc, row, args.tiles)
            img = Image.open(row["screenshot"])
            with torch.no_grad():
                out = model(input_ids=inputs["input_ids"].to("cuda"),
                            pixel_values=inputs["pixel_values"].to("cuda"),
                            labels=labels.to("cuda"))
            tok = proc.tokenizer.convert_ids_to_tokens(labels[0].tolist())[:4]
            print(f"  {row['id']:<18} img={img.size} tile={args.tiles} loss={float(out.loss):.3f} "
                  f"label={''.join(tok)}", flush=True)
        print(dry_ok := "dry run ok")
        return 0

    if args.mode == "eval":
        if not ck.exists():
            print("no checkpoint:", ck)
            return 1
        model.load_state_dict(torch.load(ck, map_location="cpu"), strict=False)
        model.eval()
    else:
        model.train()
        opt = AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr)
        scaler = torch.amp.GradScaler("cuda")
        work_dir.mkdir(parents=True, exist_ok=True)
        for ep in range(1, args.epochs + 1):
            t0, tot, n = time.time(), 0.0, 0
            for i, row in enumerate(train):
                inputs, labels = build_example(proc, row, args.tiles)
                inputs = {k: v.to("cuda") for k, v in inputs.items()}
                labels = labels.to("cuda")
                with torch.autocast("cuda", dtype=torch.float16):
                    out = model(input_ids=inputs["input_ids"],
                                pixel_values=inputs["pixel_values"], labels=labels)
                    loss = out.loss / args.accum
                scaler.scale(loss).backward()
                tot += float(loss) * args.accum
                n += 1
                if (i + 1) % args.accum == 0:
                    scaler.step(opt)
                    scaler.update()
                    opt.zero_grad(set_to_none=True)
            print(f"[ep {ep}] loss={tot / max(n, 1):.4f} {time.time() - t0:.0f}s", flush=True)
            torch.save(model.state_dict(), ck)
        model.eval()

    errs, rows = [], []
    t0 = time.time()
    for i, row in enumerate(val):
        p = eval_row(model, proc, row, args.tiles)
        tx, ty = row["params"]["x"], row["params"]["y"]
        vis = target_visible(row)
        if p is None:
            errs.append(9.9)
            rows.append({"id": row["id"], "pred": None, "visible": vis})
        else:
            e = math.hypot(p[0] / 2560 - tx / 2560, p[1] / 1440 - ty / 1440)
            errs.append(e)
            rows.append({"id": row["id"], "pred": [round(p[0]), round(p[1])],
                         "target": [tx, ty], "err_px": round(e * 2560, 1), "visible": vis})
        if (i + 1) % 24 == 0:
            e = np.array(errs)
            print(f"  {i+1}/{len(val)} hit={np.mean(e <= 0.01):.3f} "
                  f"median={np.median(e) * 2560:.0f}px {time.time() - t0:.0f}s", flush=True)

    if args.self_check:
        sc_errs = []
        for row in train[:args.self_check]:
            p = eval_row(model, proc, row, args.tiles)
            tx, ty = row["params"]["x"], row["params"]["y"]
            if p is None:
                sc_errs.append(9.9)
            else:
                sc_errs.append(math.hypot(p[0] / 2560 - tx / 2560, p[1] / 1440 - ty / 1440))
        se = np.array(sc_errs)
        print(f"[self-check] n={len(se)} hit@26px={np.mean(se <= 0.01):.3f} "
              f"median={np.median(se) * 2560:.0f}px", flush=True)

    e = np.array(errs)
    vis = np.array([r["visible"] for r in rows])
    hit = float(np.mean(e <= 0.01))
    hit_vis = float(np.mean(e[vis] <= 0.01)) if vis.any() else float("nan")
    print(f"\nM2-v2 tiles={args.tiles}: n={len(e)} hit@26px={hit:.3f} "
          f"median={np.median(e) * 2560:.0f}px <=51px={(e <= 0.02).mean():.3f}")
    print(f"  visible-only: n={int(vis.sum())} hit={hit_vis:.3f} "
          f"(invisible targets: {int((~vis).sum())})")
    print("refs: 8B 29.2% all / 34.1% visible-only on the 48-row subset | 220M 18.2/19.3% on 192")
    RESULT.write_text(json.dumps({"arm": MODEL, "tiles": args.tiles, "mode": args.mode,
                                  "n": len(e), "hit_rate": hit,
                                  "hit_rate_visible": hit_vis,
                                  "median_px": float(np.median(e) * 2560),
                                  "rows": rows}, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
