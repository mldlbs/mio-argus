"""M488: blocking-instrument offline zero-shot baseline -- Qwen3-VL-8B 4-bit on 16 M5-V pairs (4 per category).

Prereg: results/paper/M488_PREREG.md. Local offline model, 0 train, 0 collect.
"""
import json
import os
import re
import time
from pathlib import Path

os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m488_vlm_same_task_baseline.json"
MODEL_ID = "Qwen/Qwen3-VL-8B-Instruct"

CATS = [
    {"name": "inkscape_v7", "app": "Inkscape (vector editor)",
     "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json",
     "step": 2.0, "max_keys": 15, "unit": "SVG units", "skey": "x_before", "tkey": "target_x"},
    {"name": "scribus_v1", "app": "Scribus (desktop publishing)",
     "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json",
     "step": 1.0, "max_keys": 15, "unit": "pt", "skey": "x_before", "tkey": "target_x"},
    {"name": "blender_v1", "app": "Blender (3D editor)",
     "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json",
     "step": 1.0, "max_keys": 8, "unit": "units", "skey": "x_before", "tkey": "target_x"},
    {"name": "gimp_v1", "app": "GIMP (raster editor)",
     "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json",
     "step": 1.0, "max_keys": 15, "unit": "px", "skey": "x_before", "tkey": "target_x"},
]
N_PER = 4
PROMPT_TMPL = (
    "You are controlling {app}. The screenshot shows the application window with one object to move.\n"
    "Task: move the object horizontally to a target coordinate T = {target} {unit}.\n"
    "Each keyboard dose step moves the object by {step} {unit} (positive = right, negative = left); "
    "a dose is an integer clamped to [-{mx}, {mx}].\n"
    "Look at the screenshot, estimate the object's current horizontal coordinate from its position in the window, "
    "and reply with ONLY the integer dose (number of steps; negative if the object must move left) that would move "
    "the object to T. Reply with a single integer and nothing else."
)


def pick_pairs(cat, n=4):
    man = json.loads((ROOT / cat["manifest"]).read_text(encoding="utf-8"))
    pairs = []
    for t in man.get("tasks", []):
        tid = int(t.get("task", 0))
        if tid % 5 != 0:
            continue
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            xb = float(st[cat["skey"]] if st.get(cat["skey"]) is not None else t.get("start_x"))
            tgt = float(st.get(cat["tkey"]) if st.get(cat["tkey"]) is not None else t.get("target_x"))
            if tgt is None:
                continue
            true_dose = int(round((tgt - xb) / cat["step"]))
            true_dose = int(max(-cat["max_keys"], min(cat["max_keys"], true_dose)))
            pairs.append({"category": cat["name"], "task": tid, "step": int(st.get("step", 0)),
                          "png": st["png"], "x_before": xb, "target": tgt,
                          "true_dose": true_dose, "step_unit": cat["step"], "unit": cat["unit"],
                          "max_keys": cat["max_keys"], "app": cat["app"]})
            if len(pairs) >= n:
                return pairs
    return pairs


def parse_int(raw):
    s = (raw or "").strip()
    m = re.search(r"-?\d+", s)
    if not m:
        return None
    try:
        return int(m.group(0))
    except Exception:
        return None


def metrics(rows):
    vals = [r for r in rows if r.get("pred_dose") is not None]
    n = len(rows)
    invalid = sum(1 for r in rows if r.get("pred_dose") is None)
    if not vals:
        return {"n": n, "valid": 0, "invalid": invalid, "dose_exact": None, "dose_hit1": None, "mae_keys": None}
    exact = sum(1 for r in vals if r["pred_dose"] == r["true_dose"]) / n
    hit1 = sum(1 for r in vals if abs(r["pred_dose"] - r["true_dose"]) <= 1) / n
    mae = sum(abs(r["pred_dose"] - r["true_dose"]) for r in vals) / len(vals)
    return {"n": n, "valid": len(vals), "invalid": invalid,
            "dose_exact": round(exact, 4), "dose_hit1": round(hit1, 4), "mae_keys": round(mae, 4)}


def main():
    t_all = time.time()
    pairs = []
    for cat in CATS:
        ps = pick_pairs(cat, N_PER)
        print(f"[pairs] {cat['name']} n={len(ps)}", flush=True)
        pairs.extend(ps)
    res = {"status": "running", "meta": {"note": "M488 zero-shot Qwen3-VL-8B 4-bit baseline on 16 M5-V pairs",
                                         "model": MODEL_ID, "n_pairs": len(pairs)},
           "rows": [], "summary": {}, "verdict": "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    # load model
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
        prompt = PROMPT_TMPL.format(app=p["app"], target=p["target"], unit=p["unit"], step=p["step_unit"],
                                    mx=p["max_keys"])
        t1 = time.time()
        raw, err = None, None
        try:
            img = Image.open(ROOT / p["png"]).convert("RGB")
            msgs = [{"role": "user", "content": [{"type": "image", "image": img},
                                                 {"type": "text", "text": prompt}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=8, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        except Exception as e:
            err = repr(e)[:200]
        pred = parse_int(raw)
        cls = None
        if pred is not None:
            cls = int(max(-p["max_keys"], min(p["max_keys"], pred)))
        row = {**p, "prompt": prompt, "pred_raw": raw, "pred_dose": cls, "invalid": pred is None,
               "error": err, "ms": round((time.time() - t1) * 1000, 1)}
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
    res["verdict"] = "488-measurement-ok" if len(rows) == len(pairs) and len(pairs) == 16 else "partial"
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
