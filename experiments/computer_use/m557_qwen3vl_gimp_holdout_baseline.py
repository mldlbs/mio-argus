"""M557: blocking-instrument offline same-protocol Qwen3-VL-8B 4-bit baseline on GIMP holdout 20 tasks.
Input: current pre screenshot + target_template screenshot (392x248), prompt asks signed integer key presses
in [-15,15]; no app ID/numeric coords/units/step. Prereg: results/paper/M557_PREREG.md. 0 train, 0 collect.
Run with system python (transformers 5.15.1) + TRANSFORMERS_OFFLINE=1 HF_HUB_OFFLINE=1.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m488_vlm_same_task_baseline import MODEL_ID, parse_int  # noqa: E402

OUT = ROOT / "results/computer_use/m557_qwen3vl_gimp_holdout_baseline.json"
GIMP_JSON = ROOT / "results/computer_use/m551_phase1_gimp_collection.json"
PROMPT = (
    "You are controlling a desktop application with keyboard arrow keys. "
    "Image 1 is the current screenshot; Image 2 is the target template screenshot where the object is at the "
    "desired target position.\n"
    "Each left/right arrow key press moves the object horizontally (positive = right, negative = left). "
    "A signed integer dose is clamped to [-15, 15].\n"
    "Look at both images and reply with ONLY a single signed integer number of key presses that would make the "
    "object's horizontal position in Image 1 match its position in Image 2. "
    "Reply with the integer and nothing else."
)


def clamp15(v):
    return int(max(-15, min(15, int(v))))


def metrics(rows):
    vals = [r for r in rows if r.get("pred_dose") is not None]
    n = len(rows)
    invalid = n - len(vals)
    if not vals:
        return {"n": n, "valid": 0, "invalid": invalid, "dose_exact": None, "dose_hit1": None, "mae_keys": None}
    exact = sum(1 for r in vals if r["pred_dose"] == r["true_dose"]) / n
    hit1 = sum(1 for r in vals if abs(r["pred_dose"] - r["true_dose"]) <= 1) / n
    mae = sum(abs(r["pred_dose"] - r["true_dose"]) for r in vals) / len(vals)
    zero_mae = sum(abs(r["true_dose"]) for r in vals) / len(vals)
    return {"n": n, "valid": len(vals), "invalid": invalid, "dose_exact": round(exact, 4),
            "dose_hit1": round(hit1, 4), "mae_keys": round(mae, 3),
            "zero_dose_baseline_mae_keys": round(zero_mae, 3)}


def main():
    t_all = time.time()
    d = json.loads(GIMP_JSON.read_text(encoding="utf-8"))
    pairs = []
    for r in d.get("tasks", []):
        if not r.get("success"):
            continue
        start_x, target_x = float(r["start_x"]), float(r["target_x"])
        true_dose = clamp15(round((target_x - start_x) / 1.0))
        pairs.append({"task": int(r["task"]), "start_x": start_x, "target_x": target_x,
                      "pre_png": r["pre_png"], "target_template_png": r["target_template_png"],
                      "true_dose": true_dose})
    res = {"status": "running",
           "meta": {"note": "M557 same-protocol Qwen3-VL-8B 4-bit baseline on GIMP holdout 20 Phase-1 Task A tasks: "
                            "two 392x248 images (current + target template) -> signed integer dose [-15,15]; "
                            "no app ID/coords/units; 0 train/0 collect",
                    "model": MODEL_ID, "n_pairs": len(pairs)},
           "rows": [], "summary": {}, "verdict": "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    import torch
    from PIL import Image
    from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration
    t0 = time.time()
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        MODEL_ID, quantization_config=bnb, device_map={"": 0},
        torch_dtype=torch.float16, attn_implementation="sdpa").eval()
    proc = AutoProcessor.from_pretrained(MODEL_ID)
    load_s = round(time.time() - t0, 1)
    res["meta"]["load_seconds"] = load_s
    res["meta"]["mem_alloc_gb"] = round(torch.cuda.memory_allocated(0) / 1e9, 2)
    print(f"[model] loaded in {load_s}s alloc={res['meta']['mem_alloc_gb']}GB", flush=True)
    rows = []
    for i, p in enumerate(pairs, 1):
        t1 = time.time()
        raw, err = None, None
        try:
            im1 = Image.open(ROOT / p["pre_png"]).convert("RGB")
            im2 = Image.open(ROOT / p["target_template_png"]).convert("RGB")
            content = [{"type": "image", "image": im1}, {"type": "image", "image": im2},
                       {"type": "text", "text": PROMPT}]
            msgs = [{"role": "user", "content": content}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[im1, im2], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=8, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        except Exception as e:
            err = repr(e)[:200]
        pred = parse_int(raw)
        cls = clamp15(pred) if pred is not None else None
        row = {**p, "prompt": PROMPT, "pred_raw": raw, "pred_dose": cls, "invalid": pred is None,
               "error": err, "ms": round((time.time() - t1) * 1000, 1)}
        rows.append(row)
        print(f"[{i:02d}/{len(pairs)}] gimp t{p['task']} true={p['true_dose']} raw={raw!r} pred={cls} "
              f"ms={row['ms']} err={err}", flush=True)
        res["rows"] = rows
        res["summary"] = {"overall": metrics(rows)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    res["status"] = "ok"
    res["meta"]["seconds"] = round(time.time() - t_all, 1)
    res["verdict"] = "557-measurement-ok" if len(rows) == len(pairs) == 20 else "partial"
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
