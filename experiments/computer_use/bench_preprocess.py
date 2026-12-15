"""M110: paired offline benchmark of baseline AutoProcessor vs GPU torch bicubic preprocessing.

Baseline: proc(text=..., images=..., return_tensors="pt").to("cuda") + fp16 pixel_values.
Fast:     tokenizer + uint8->GPU + F.interpolate(bicubic) + normalize + fp16.
Same model / beams=3 / max_new_tokens=8 as online `--policy fast --max-new-tokens 8`.
Writes results/computer_use/m110_preprocess_bench.json.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as TF  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402
import finetune_florence_tk as F  # noqa: E402


def load_frames(n_frames, cw, ch):
    rows = json.load(open(ROOT / "artifacts/computer_use_inloop/eval_distinct2/demo.json", encoding="utf-8"))
    try:
        sp = json.load(open(ROOT / "results/computer_use/eval_distinct2_splits.json", encoding="utf-8"))
        val_layouts = set(sp.get("val", [])) if isinstance(sp, dict) else set()
        val = [r for r in rows if r.get("meta", {}).get("task") in val_layouts] if val_layouts else rows
    except Exception:
        val = rows
    if not val:
        val = rows
    by_shot = {}
    for r in val:
        by_shot.setdefault(r["screenshot"], []).append(r)
    frames = []
    for shot, rs in list(by_shot.items())[:n_frames]:
        x0 = y0 = 10**9
        x1 = y1 = -10**9
        for r in rs:
            bx, by, bw, bh = F.box_of(r)
            x0, y0 = min(x0, bx), min(y0, by)
            x1, y1 = max(x1, bx + bw), max(y1, by + bh)
        sw, sh = rs[0]["screen"]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        bx = max(0, min(int(round(cx - cw / 2.0)), sw - cw))
        by_ = max(0, min(int(round(cy - ch / 2.0)), sh - ch))
        img = Image.open(shot).convert("RGB")
        kx, ky = img.size[0] / sw, img.size[1] / sh
        feed = img.crop((int(bx * kx), int(by_ * ky), int((bx + cw) * kx), int((by_ + ch) * ky)))
        prompt = F.TASK + F.phrase_of(rs[0]["instruction"]) + " button"
        frames.append({"id": rs[0]["id"], "image": feed, "prompt": prompt, "crop": [bx, by_, cw, ch]})
    return frames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=12)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--beams", type=int, default=3)
    ap.add_argument("--ntok", type=int, default=8)
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/computer_use_inloop/florence_tk_distinct2/student.pth"))
    ap.add_argument("--out", default=str(ROOT / "results/computer_use/m110_preprocess_bench.json"))
    args = ap.parse_args()

    frames = load_frames(args.frames, 1072, 508)
    print(f"[data] frames={len(frames)}", flush=True)
    model = AutoModelForCausalLM.from_pretrained(F.MODEL, trust_remote_code=True, torch_dtype=torch.float16)
    model.load_state_dict(torch.load(args.ckpt, map_location="cpu"), strict=False)
    model.to("cuda").eval()
    proc = AutoProcessor.from_pretrained(F.MODEL, trust_remote_code=True)
    mean = torch.tensor([0.485, 0.456, 0.406], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
    W, H = frames[0]["image"].size

    def baseline_inputs(fr):
        inputs = proc(text=fr["prompt"], images=fr["image"], return_tensors="pt").to("cuda")
        inputs["pixel_values"] = inputs["pixel_values"].to(torch.float16)
        return inputs

    def fast_inputs(fr, antialias):
        txt = proc._construct_prompts([fr["prompt"]])
        tok = proc.tokenizer(txt, return_tensors="pt")
        arr = np.asarray(fr["image"], dtype=np.uint8)
        t = torch.from_numpy(arr).to("cuda").permute(2, 0, 1).unsqueeze(0).float().div_(255.0)
        t = TF.interpolate(t, size=(768, 768), mode="bicubic", align_corners=False, antialias=antialias)
        t = (t - mean) / std
        return {"input_ids": tok["input_ids"].to("cuda"),
                "attention_mask": tok["attention_mask"].to("cuda"),
                "pixel_values": t.half()}

    # tokenizer consistency on all frames
    ids_match = 0
    for fr in frames:
        b = baseline_inputs(fr)
        f = fast_inputs(fr, True)
        if b["input_ids"].shape == f["input_ids"].shape and bool((b["input_ids"] == f["input_ids"]).all()):
            ids_match += 1
    print(f"[tok] input_ids match {ids_match}/{len(frames)}", flush=True)

    def timed(arm, fn, n_repeats):
        for i in range(2):
            _ = fn(frames[i % len(frames)])
        torch.cuda.synchronize()
        times = []
        for _ in range(n_repeats):
            for fr in frames:
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                _ = fn(fr)
                torch.cuda.synchronize()
                times.append((time.perf_counter() - t0) * 1000.0)
        return {"arm": arm, "median_ms": round(statistics.median(times), 2),
                "mean_ms": round(statistics.mean(times), 2),
                "times_ms": [round(t, 2) for t in times]}

    base_t = timed("baseline_processor", baseline_inputs, args.repeats)
    print(f"[baseline] median={base_t['median_ms']} ms mean={base_t['mean_ms']} ms", flush=True)

    fast_t = timed("fast_gpu_bicubic_aa_true", lambda fr: fast_inputs(fr, True), args.repeats)
    print(f"[fast aa=True] median={fast_t['median_ms']} ms mean={fast_t['mean_ms']} ms", flush=True)

    def boxes_for(fn, aa=None):
        boxes = []
        for fr in frames:
            inputs = fn(fr) if aa is None else fn(fr, aa)
            with torch.no_grad():
                gen = model.generate(input_ids=inputs["input_ids"], pixel_values=inputs["pixel_values"],
                                     max_new_tokens=args.ntok, num_beams=args.beams, do_sample=False)
            txt = proc.batch_decode(gen, skip_special_tokens=False)[0]
            b = F.first_box(txt)
            boxes.append(None if b is None else ((b[0] + b[2]) / 2000.0, (b[1] + b[3]) / 2000.0))
        return boxes

    base_boxes = boxes_for(baseline_inputs)
    fast_boxes = boxes_for(fast_inputs, True)

    def compare(boxes):
        diffs, same = [], 0
        for a, b in zip(base_boxes, boxes):
            if a is None and b is None:
                same += 1
            elif a is not None and b is not None:
                dx = (a[0] - b[0]) * W
                dy = (a[1] - b[1]) * H
                d = (dx * dx + dy * dy) ** 0.5
                diffs.append(d)
                if d <= 2.0:
                    same += 1
        return same, (max(diffs) if diffs else 0.0)

    same, maxdiff = compare(fast_boxes)
    print(f"[fast aa=True] boxes within 2px: {same}/{len(frames)} maxdiff={maxdiff:.2f}px", flush=True)

    chosen = {"variant": "aa_true", "timer": fast_t, "boxes": fast_boxes, "same": same, "maxdiff": maxdiff}
    aa_false_checked = False
    if same < len(frames) or maxdiff > 2.0:
        aa_false_checked = True
        fast_t2 = timed("fast_gpu_bicubic_aa_false", lambda fr: fast_inputs(fr, False), args.repeats)
        fast_boxes2 = boxes_for(fast_inputs, False)
        same2, maxdiff2 = compare(fast_boxes2)
        print(f"[fast aa=False] median={fast_t2['median_ms']} ms boxes {same2}/{len(frames)} maxdiff={maxdiff2:.2f}px", flush=True)
        if maxdiff2 < maxdiff:
            chosen = {"variant": "aa_false", "timer": fast_t2, "boxes": fast_boxes2, "same": same2, "maxdiff": maxdiff2}

    chosen_t = chosen["timer"]
    saving = base_t["median_ms"] - chosen_t["median_ms"]
    projected = round(189.0 - max(0.0, saving), 1)
    passed = bool(chosen["same"] == len(frames) and chosen["maxdiff"] <= 2.0
                  and chosen_t["median_ms"] <= 10.0 and saving >= 30.0)
    result = {
        "meta": {"frames": len(frames), "repeats": args.repeats, "beams": args.beams, "ntok": args.ntok,
                 "dtype": "fp16", "ckpt": args.ckpt, "crop_wh": [W, H], "input_ids_match": ids_match},
        "arms": [base_t, fast_t],
        "aa_false_checked": aa_false_checked,
        "chosen_variant": chosen["variant"],
        "boxes_within_2px": chosen["same"],
        "max_box_diff_px": round(chosen["maxdiff"], 3),
        "saving_ms": round(saving, 2),
        "projected_step_ms_from_189": projected,
        "pass_criteria": passed,
    }
    if aa_false_checked and chosen["variant"] == "aa_false":
        result["arms"].append(chosen_t)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {args.out}", flush=True)
    print(f"[summary] base={base_t['median_ms']}ms fast={chosen_t['median_ms']}ms saving={saving:.1f}ms "
          f"boxes={chosen['same']}/{len(frames)} maxdiff={chosen['maxdiff']:.2f}px "
          f"projected_step={projected}ms PASS={passed}", flush=True)


if __name__ == "__main__":
    main()
