"""Dump per-row predictions for an eval set so failure modes can be analysed without re-running the model.

Usage:
  python experiments/computer_use/dump_preds.py --dataset eval30 --crop 161,227,1072,508 \
      --ckpt <path> --out results/computer_use/preds_b1_eval30.json
"""
import argparse
import json
import sys
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForCausalLM, AutoProcessor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from finetune_florence_tk import DATASETS, MODEL, TASK, first_box, phrase_of  # noqa: E402

BIN = 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--crop", required=True, help="x,y,w,h")
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    data, _, _, _, _ = DATASETS[args.dataset]
    rows = json.load(open(data, encoding="utf-8"))
    crop = tuple(int(v) for v in args.crop.split(","))

    # per-screenshot crop, centred on that screenshot's own button grid (same rule as training)
    per, bbox = {}, {}
    for r in rows:
        per.setdefault(r["screenshot"], []).append(r)
        x, y, w, h = r["meta"]["rect"]
        a = bbox.setdefault(r["screenshot"], [x, y, x + w, y + h])
        a[0] = min(a[0], x); a[1] = min(a[1], y)
        a[2] = max(a[2], x + w); a[3] = max(a[3], y + h)
    boxes = {}
    for shot, a in bbox.items():
        cx, cy = (a[0] + a[2]) / 2, (a[1] + a[3]) / 2
        boxes[shot] = (int(round(cx - crop[2] / 2)), int(round(cy - crop[3] / 2)), crop[2], crop[3])

    model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True, torch_dtype=torch.float32)
    model.load_state_dict(torch.load(args.ckpt, map_location="cpu"), strict=False)
    model.to("cuda").eval()
    proc = AutoProcessor.from_pretrained(MODEL, trust_remote_code=True)

    out = []
    for shot in sorted(per):
        b = boxes[shot]
        img = Image.open(shot).convert("RGB").crop((b[0], b[1], b[0] + b[2], b[1] + b[3]))
        W, H = img.size
        for r in per[shot]:
            inputs = proc(text=TASK + phrase_of(r["instruction"]) + " button", images=img,
                          return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(input_ids=inputs["input_ids"],
                                     pixel_values=inputs["pixel_values"],
                                     max_new_tokens=24, num_beams=3, do_sample=False)
            box = first_box(proc.batch_decode(gen, skip_special_tokens=False)[0])
            pred = None
            if box:
                pred = [b[0] + (box[0] + box[2]) / 2 / BIN * W,
                        b[1] + (box[1] + box[3]) / 2 / BIN * H]
            out.append({"id": r["id"], "task": r["meta"]["task"], "shot": shot,
                        "label": phrase_of(r["instruction"]), "truth": [r["params"]["x"], r["params"]["y"]],
                        "rect": r["meta"]["rect"], "pred": pred, "crop": list(b)})

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for o in out if o["pred"] and
             ((o["pred"][0] - o["truth"][0]) ** 2 + (o["pred"][1] - o["truth"][1]) ** 2) ** 0.5 <= 26)
    print(f"[dump] {len(out)} rows -> {args.out} | hit@26px {ok}/{len(out)} = {100.0 * ok / len(out):.0f}%")


if __name__ == "__main__":
    main()
