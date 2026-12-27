"""M667 (00:00-07:00 window, standalone teacher probe): Qwen3-VL-8B-Instruct 4-bit
zero-shot single-image x-coordinate probe on GIMP seed60 (20 pre+tpl images, eval-only)
and synthetic base first 20 pairs; compare against M550/frozen detector/analytic truth.
0 training, 0 collection. Prereg: results/paper/M667_PREREG.md.
Run with system python (transformers 5.15.1 + bitsandbytes).
"""
import json
import os
import re
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration  # noqa: E402

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m667_qwen3vl_teacher_probe.json"
SYNTH = ROOT / "artifacts/computer_use/m5v/synth/m658"
HF_SNAP = Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--Qwen--Qwen3-VL-8B-Instruct/snapshots"
W = 392
PROMPT = ("What is the horizontal pixel x-coordinate (0-392) of the center of the most saturated colored object? "
          "Reply only one integer.")


def generic_center_rel(path):
    img = cv2.imread(str(ROOT / path))
    if img is None:
        return None
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        return None
    cands = []
    for k in range(1, n):
        area = int(stats[k, cv2.CC_STAT_AREA])
        if area < 20:
            continue
        x, y, ww, hh = [int(stats[k, i]) for i in range(4)]
        touches = bool(x <= 0 or y <= 0 or x + ww >= w or y + hh >= h)
        cands.append((k, area, touches))
    if not cands:
        return None
    interior = [c for c in cands if not c[2]]
    pool = interior if interior else cands
    k = max(pool, key=lambda c: c[1])[0]
    return float(cents[k][0] / w) * W


def clamp_dose(v):
    return int(max(-15, min(15, int(round(v)))))


def main():
    t_all = time.time()
    snapshot = str(list(HF_SNAP.iterdir())[0])
    print("[load] qwen snapshot", snapshot, flush=True)
    proc = AutoProcessor.from_pretrained(snapshot, local_files_only=True)
    qbc = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
    model = Qwen3VLForConditionalGeneration.from_pretrained(snapshot, local_files_only=True,
                                                           quantization_config=qbc, device_map="cuda").eval()
    mem_gb = round(float(torch.cuda.memory_allocated()) / 1e9, 2)
    print(f"[load] model ready mem={mem_gb}GB elapsed={round(time.time()-t_all,1)}s", flush=True)
    cache = {}

    def ask(rel_path):
        if rel_path in cache:
            return cache[rel_path]
        img = Image.open(ROOT / rel_path).convert("RGB")
        messages = [{"role": "user", "content": [{"type": "image", "image": img},
                                                 {"type": "text", "text": PROMPT}]}]
        text = proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=8, do_sample=False)
        gen = proc.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        nums = re.findall(r"-?\d+(?:\.\d+)?", gen)
        val = None
        for s in nums:
            try:
                v = float(s)
                if 0 <= v <= W:
                    val = v
                    break
            except Exception:
                pass
        cache[rel_path] = {"raw": gen.strip(), "x": val}
        return cache[rel_path]

    # GIMP seed60 (20 tasks, pre + target_template)
    d60 = json.loads((ROOT / "results/computer_use/m551_phase1_gimp_collection.json").read_text(encoding="utf-8"))
    dt = json.loads((ROOT / "results/computer_use/m636_translation_tta_study.json").read_text(encoding="utf-8"))
    rm = {int(r["task"]): r for r in dt["rows"]["seed60"]["five_12345"]["shift0"]}
    g_center_errs, g_pairs = [], []
    for r in d60["tasks"]:
        if not r.get("success"):
            continue
        tid = int(r["task"])
        out1 = ask(r["pre_png"])
        out2 = ask(r["target_template_png"])
        c1_true = generic_center_rel(r["pre_png"])
        c2_true = generic_center_rel(r["target_template_png"])
        if out1["x"] is not None and c1_true is not None:
            g_center_errs.append(abs(out1["x"] - c1_true))
        if out2["x"] is not None and c2_true is not None:
            g_center_errs.append(abs(out2["x"] - c2_true))
        rr = rm[tid]
        if out1["x"] is not None and out2["x"] is not None:
            d_pred = (out2["x"] - out1["x"]) / W
            d_true = float(rr["d_true"])
            pkk = float(rr["pkk"])
            true_keys = float(rr["true_keys"])
            err_px = abs(d_pred - d_true) * W
            err_keys = err_px / pkk
            pred_keys = d_pred * W / pkk
            g_pairs.append({"task": tid, "x_cur": out1["x"], "x_tgt": out2["x"],
                            "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                            "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                            "le1key": bool(err_keys <= 1.0),
                            "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                            "pkk": round(pkk, 5), "true_keys": true_keys,
                            "raw1": out1["raw"], "raw2": out2["raw"]})
        print(f"[gimp task {tid:02d}] x1={out1['x']} x2={out2['x']} true_d={rr['d_true']}", flush=True)

    # synthetic base first 20 pairs (analytic centers)
    sb = json.loads((SYNTH / "base_manifest.json").read_text(encoding="utf-8"))[:20]
    s_center_errs, s_pairs = [], []
    for r in sb:
        out1 = ask(r["current_png"])
        out2 = ask(r["target_png"])
        if out1["x"] is not None:
            s_center_errs.append(abs(out1["x"] - float(r["x0_px"])))
        if out2["x"] is not None:
            s_center_errs.append(abs(out2["x"] - float(r["xt_px"])))
        if out1["x"] is not None and out2["x"] is not None:
            d_pred = (out2["x"] - out1["x"]) / W
            d_true = float(r["d_norm"])
            pkk = float(r["pkk"])
            true_keys = float(r["true_keys"])
            err_px = abs(d_pred - d_true) * W
            err_keys = err_px / pkk
            pred_keys = d_pred * W / pkk
            s_pairs.append({"id": r["id"], "d_true": round(d_true, 6), "d_pred": round(d_pred, 6),
                            "err_px": round(err_px, 4), "err_keys": round(err_keys, 3),
                            "le1key": bool(err_keys <= 1.0),
                            "clamp_err": abs(clamp_dose(pred_keys) - clamp_dose(true_keys)),
                            "pkk": round(pkk, 5), "true_keys": true_keys})

    def dist(vals):
        a = np.array([v for v in vals if v is not None], dtype=float)
        if len(a) == 0:
            return {"n": 0}
        return {"n": int(len(a)), "mae": round(float(np.mean(a)), 3), "median": round(float(np.median(a)), 3),
                "max": round(float(np.max(a)), 3), "p90": round(float(np.percentile(a, 90)), 3)}

    def pair_summary(pairs):
        n = len(pairs)
        if n == 0:
            return {"n": 0}
        return {"n": n,
                "visual_err_px_mae": round(sum(p["err_px"] for p in pairs) / n, 4),
                "visual_err_px_max": round(max(p["err_px"] for p in pairs), 4),
                "visual_err_keys_mae": round(sum(p["err_keys"] for p in pairs) / n, 3),
                "visual_le1key_rate": round(sum(1 for p in pairs if p["le1key"]) / n, 4),
                "key_mae_clamped15": round(sum(p["clamp_err"] for p in pairs) / n, 3),
                "key_dose_hit1_clamped15": round(sum(1 for p in pairs if p["clamp_err"] <= 1) / n, 4)}

    g_pair_sum = pair_summary(g_pairs)
    s_pair_sum = pair_summary(s_pairs)
    teacher_viable = bool(g_pair_sum.get("visual_err_px_mae", 99) <= 0.15 and
                          g_pair_sum.get("visual_le1key_rate", 0) >= 0.70 and
                          s_pair_sum.get("visual_err_px_mae", 99) <= 0.15)
    res = {
        "status": "ok",
        "meta": {"note": "M667 window standalone teacher probe: Qwen3-VL-8B-Instruct 4-bit NF4 zero-shot single-image "
                         "x-coordinate prompt on GIMP seed60 20 tasks (40 images eval-only) and synthetic base first 20 "
                         "pairs (40 images analytic truth); 0 training/0 collection; GIMP no tuning",
                 "model": "Qwen3-VL-8B-Instruct (local cache)", "mem_gb": mem_gb,
                 "n_images": len(cache), "elapsed_seconds": round(time.time() - t_all, 1),
                 "gimp_center_err_px": dist(g_center_errs),
                 "synthetic_center_err_px": dist(s_center_errs),
                 "gimp_pair_disp": g_pair_sum,
                 "synthetic_pair_disp": s_pair_sum,
                 "teacher_viable": teacher_viable,
                 "decision_rule": "viable if GIMP displacement px MAE <=0.15 and le1>=0.70 and synthetic <=0.15"},
        "gimp_pairs": g_pairs,
        "synthetic_pairs": s_pairs,
        "verdict": "667-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[gimp center]", res["meta"]["gimp_center_err_px"], "pair", g_pair_sum, flush=True)
    print("[synth center]", res["meta"]["synthetic_center_err_px"], "pair", s_pair_sum, flush=True)
    print("[teacher_viable]", teacher_viable, "elapsed", res["meta"]["elapsed_seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
