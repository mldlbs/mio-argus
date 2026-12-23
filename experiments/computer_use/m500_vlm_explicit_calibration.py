"""M500: blocking-instrument offline explicit pixel->native calibration prompt baseline.
Qwen3-VL-8B 4-bit (system python transformers 5.15.1) on same 16 M5-V holdout pairs as M488/M490.
Prereg: results/paper/M500_PREREG.md. Local offline model, 0 train, 0 collect.
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
from m488_vlm_same_task_baseline import CATS, MODEL_ID, N_PER, pick_pairs, parse_int, metrics  # noqa: E402

OUT = ROOT / "results/computer_use/m500_vlm_explicit_calibration.json"
PROMPT_TMPL = (
    "You are controlling {app}. The screenshot (392x248 pixels) shows the application window with one colored "
    "(red or magenta) object to move.\n"
    "Task: move the object horizontally to target coordinate T = {target} {unit}.\n"
    "Each keyboard dose step moves the object by {step} {unit} (positive dose = right, negative = left); "
    "integer dose clamped to [-{mx}, {mx}].\n"
    "Explicit pixel-to-coordinate calibration for this app: if the horizontal center of the colored object is at "
    "image pixel column p (0 = left edge, 391 = right edge), then its native horizontal coordinate is "
    "x ≈ {a:.4f} * p + ({b:.4f}) {unit}. This linear mapping was fitted from training screenshots.\n"
    "Steps: (1) look at the screenshot and estimate p = horizontal pixel column of the colored object's center; "
    "(2) compute x from the calibration formula; (3) compute dose = round((T - x) / {step}), clamped to "
    "[-{mx}, {mx}].\n"
    "Reply with ONLY the single integer dose and nothing else."
)


def fit_calibration(cat):
    import numpy as np
    from PIL import Image
    man = json.loads((ROOT / cat["manifest"]).read_text(encoding="utf-8"))
    xs, ps = [], []
    for t in man.get("tasks", []):
        tid = int(t.get("task", 0))
        if tid % 5 == 0:
            continue
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            xb = st.get(cat["skey"]) if st.get(cat["skey"]) is not None else t.get("start_x")
            if xb is None:
                continue
            fp = ROOT / st["png"]
            if not fp.exists():
                continue
            im = np.asarray(Image.open(fp).convert("RGB")).astype(np.int16)
            R, G, B = im[..., 0], im[..., 1], im[..., 2]
            if cat["name"] == "blender_v1":
                m = (R > 150) & (G < 150) & (B > 100) & ((R - G) > 60) & ((B - G) > 40)
            else:
                m = (R > 150) & (G < 110) & (B < 110)
            if int(m.sum()) < 10:
                continue
            _, xx = np.nonzero(m)
            xs.append(float(xb))
            ps.append(float(xx.mean()))
    xs = np.array(xs)
    ps = np.array(ps)
    A = np.vstack([ps, np.ones_like(ps)]).T
    coef, _, _, _ = np.linalg.lstsq(A, xs, rcond=None)
    pred = A @ coef
    r2 = float(1 - ((pred - xs) ** 2).sum() / max(1e-12, ((xs - xs.mean()) ** 2).sum()))
    mae = float(np.abs(pred - xs).mean())
    return {"a": float(coef[0]), "b": float(coef[1]), "r2": round(r2, 4), "mae_units": round(mae, 3),
            "n_rows": int(len(xs)), "x_min": float(xs.min()), "x_max": float(xs.max()),
            "p_min": round(float(ps.min()), 1), "p_max": round(float(ps.max()), 1)}


def main():
    t_all = time.time()
    pairs = []
    for cat in CATS:
        ps = pick_pairs(cat, N_PER)
        pairs.extend(ps)
    cat_by = {c["name"]: c for c in CATS}
    calib = {c["name"]: fit_calibration(c) for c in CATS}
    res = {"status": "running",
           "meta": {"note": "M500 explicit pixel-to-native calibration prompt Qwen3-VL-8B 4-bit baseline on same 16 "
                            "M5-V holdout pairs; calibration fitted from non-holdout training task PNGs",
                    "model": MODEL_ID, "n_pairs": len(pairs), "calibration": calib},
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
    print("[calib]", json.dumps(calib, ensure_ascii=False), flush=True)
    rows = []
    for i, p in enumerate(pairs, 1):
        c = cat_by[p["category"]]
        cal = calib[p["category"]]
        prompt = PROMPT_TMPL.format(app=c["app"], target=p["target"], unit=p["unit"], step=c["step"],
                                    mx=c["max_keys"], a=cal["a"], b=cal["b"])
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
                          "by_category": {cc["name"]: metrics([r for r in rows if r["category"] == cc["name"]])
                                          for cc in CATS}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    res["status"] = "ok"
    res["meta"]["seconds"] = round(time.time() - t_all, 1)
    res["verdict"] = "500-measurement-ok" if len(rows) == 16 and len(pairs) == 16 else "partial"
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
