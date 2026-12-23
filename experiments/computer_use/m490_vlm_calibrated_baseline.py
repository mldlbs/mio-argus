"""M490: blocking-instrument offline few-shot (2 worked examples/app) Qwen3-VL-8B 4-bit baseline on same 16 M5-V pairs.

Prereg: results/paper/M490_PREREG.md. Local offline model, 0 train, 0 collect.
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
from m488_vlm_same_task_baseline import CATS, MODEL_ID, N_PER, pick_pairs, parse_int, metrics  # noqa: E402

OUT = ROOT / "results/computer_use/m490_vlm_calibrated_baseline.json"
QUERY_TMPL = (
    "Now the actual query. App: {app}. Target T = {target} {unit}. Each dose step moves the object by {step} {unit} "
    "(positive right, negative left), integer dose clamped to [-{mx}, {mx}]. Reply with ONLY the integer dose."
)
EX_TMPL = (
    "Example {k}: App {app}. Target T = {target} {unit}; each step = {step} {unit} (clamped +-{mx}). "
    "The object's current coordinate in this example is {xb} {unit}, so the correct integer dose is {dose} "
    "(dose = round((T - current_x)/step), clamped)."
)


def pick_examples(cat, n=2):
    man = json.loads((ROOT / cat["manifest"]).read_text(encoding="utf-8"))
    ex = []
    for t in man.get("tasks", []):
        tid = int(t.get("task", 0))
        if tid % 5 == 0:
            continue
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            xb = float(st.get("x_before") if st.get("x_before") is not None else t.get("start_x"))
            tgt = float(st.get("target_x") if st.get("target_x") is not None else t.get("target_x"))
            d = int(round((tgt - xb) / cat["step"]))
            d = int(max(-cat["max_keys"], min(cat["max_keys"], d)))
            if d == 0:
                continue
            ex.append({"png": st["png"], "target": tgt, "xb": xb, "dose": d})
            if len(ex) >= n:
                return ex
    return ex


def main():
    t_all = time.time()
    pairs = []
    for cat in CATS:
        ps = pick_pairs(cat, N_PER)
        pairs.extend(ps)
    cat_by = {c["name"]: c for c in CATS}
    examples = {c["name"]: pick_examples(c, 2) for c in CATS}
    res = {"status": "running",
           "meta": {"note": "M490 few-shot (2 worked examples/app) Qwen3-VL-8B 4-bit baseline on same 16 M5-V pairs",
                    "model": MODEL_ID, "n_pairs": len(pairs),
                    "examples_per_category": {k: len(v) for k, v in examples.items()}},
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
    print(f"[model] loaded in {load_s}s", flush=True)
    rows = []
    for i, p in enumerate(pairs, 1):
        cat = cat_by[p["category"]]
        content = []
        for k, ex in enumerate(examples[p["category"]], 1):
            content.append({"type": "image", "image": Image.open(ROOT / ex["png"]).convert("RGB")})
            content.append({"type": "text", "text": EX_TMPL.format(k=k, app=cat["app"], target=ex["target"],
                                                                    unit=cat["unit"], step=cat["step"],
                                                                    mx=cat["max_keys"], xb=ex["xb"], dose=ex["dose"])})
        content.append({"type": "image", "image": Image.open(ROOT / p["png"]).convert("RGB")})
        content.append({"type": "text", "text": QUERY_TMPL.format(app=cat["app"], target=p["target"],
                                                                  unit=cat["unit"], step=cat["step"],
                                                                  mx=cat["max_keys"])})
        t1 = time.time()
        raw, err = None, None
        try:
            msgs = [{"role": "user", "content": content}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            imgs = [c["image"] for c in content if c["type"] == "image"]
            inputs = proc(text=[text], images=imgs, return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=8, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        except Exception as e:
            err = repr(e)[:200]
        pred = parse_int(raw)
        cls = int(max(-p["max_keys"], min(p["max_keys"], pred))) if pred is not None else None
        row = {**p, "pred_raw": raw, "pred_dose": cls, "invalid": pred is None, "error": err,
               "ms": round((time.time() - t1) * 1000, 1)}
        rows.append(row)
        print(f"[{i:02d}/{len(pairs)}] {p['category']} t{p['task']} s{p['step']} true={p['true_dose']} "
              f"raw={raw!r} pred={cls} ms={row['ms']} err={err}", flush=True)
        res["rows"] = rows
        res["summary"] = {"overall": metrics(rows),
                          "by_category": {c["name"]: metrics([r for r in rows if r["category"] == c["name"]])
                                          for c in CATS}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    res["status"] = "ok"
    res["meta"]["seconds"] = round(time.time() - t_all, 1)
    res["verdict"] = "490-measurement-ok" if len(rows) == 16 and len(pairs) == 16 else "partial"
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
