"""M741: same-input local Qwen3-VL-8B-Instruct 4-bit zero-shot click baseline
on the 63 saved M740 base screenshots (6 apps / 21 targets x3 trials).
Offline GPU inference only; 0 training/0 collection. Blocking-instrument for
H' same-input comparison. Prereg: results/paper/M741_PREREG.md.
"""
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
M740_JSON = ROOT / "results/computer_use/m740_ensemble_full_suite_v6_guarded.json"
OUT = ROOT / "results/computer_use/m741_qwen3vl8b_sameinput_m740_screens.json"
W, H = 2560, 1440
QW, QH = 800, 450


def main():
    t_all = time.time()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import numpy as np
    import torch
    from PIL import Image
    from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

    data = json.loads(M740_JSON.read_text(encoding="utf-8"))
    items = []
    for key, rows in data["results"].items():
        app, target = key.split(":", 1)
        for r in rows:
            items.append({"app": app, "target": target, "trial": r.get("trial"),
                          "screenshot": r.get("screenshot_base"),
                          "rect": r.get("uia_gt_rect"), "role": r.get("uia_gt_role")})
    assert len(items) == 63, len(items)
    for it in items:
        assert it["screenshot"] and (ROOT / it["screenshot"]).exists(), it
        assert it["rect"] and len(it["rect"]) == 4, it
    print(f"[items] {len(items)} screenshots, apps {sorted({i['app'] for i in items})}, "
          f"targets {len({(i['app'], i['target']) for i in items})}", flush=True)

    snap = str(list((Path(os.environ["USERPROFILE"]) / ".cache/huggingface/hub/models--Qwen--Qwen3-VL-8B-Instruct/snapshots").iterdir())[0])
    t0 = time.time()
    proc = AutoProcessor.from_pretrained(snap, local_files_only=True)
    qbc = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.float16)
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        snap, local_files_only=True, quantization_config=qbc, device_map="cuda").eval()
    load_s = round(time.time() - t0, 1)
    print(f"[model] loaded in {load_s}s snap={snap}", flush=True)

    sx, sy = W / QW, H / QH
    cache = {}
    rows_out = []
    for qi, it in enumerate(items):
        rel = it["screenshot"]
        if rel not in cache:
            cache[rel] = Image.open(ROOT / rel).convert("RGB").resize((QW, QH), Image.BILINEAR)
        img = cache[rel]
        role_word = (it["role"] or "control").lower()
        prompt = (f"Click the '{it['target']}' {role_word}. The screenshot is {QW}x{QH} pixels. "
                  "Reply with only the pixel coordinates x,y.")
        messages = [{"role": "user", "content": [{"type": "image", "image": img},
                                                 {"type": "text", "text": prompt}]}]
        text = proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
        t1 = time.time()
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=12, do_sample=False)
        gen = proc.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        nums = re.findall(r"-?\d+", gen)
        xy = None
        if len(nums) >= 2:
            try:
                xy = [int(nums[0]), int(nums[1])]
            except Exception:
                xy = None
        xy_orig = None if xy is None else [round(xy[0] * sx, 1), round(xy[1] * sy, 1)]
        rx, ry, rw, rh = it["rect"]
        hit = bool(xy_orig is not None and rx <= xy_orig[0] <= rx + rw and ry <= xy_orig[1] <= ry + rh)
        row = {**it, "prompt": prompt, "raw": gen.strip()[:100], "xy": xy, "xy_orig": xy_orig,
               "hit": hit, "gen_seconds": round(time.time() - t1, 2)}
        rows_out.append(row)
        print(f"[qwen {qi+1}/{len(items)}] {it['app']}:{it['target']} r{it['trial']} hit={hit} "
              f"xy={xy} orig={xy_orig} raw={gen.strip()[:40]!r} t={row['gen_seconds']}s", flush=True)

    n = len(rows_out)
    hits = sum(1 for r in rows_out if r["hit"])
    per_app = {}
    for app in sorted({r["app"] for r in rows_out}):
        sub = [r for r in rows_out if r["app"] == app]
        per_app[app] = {"n": len(sub), "hit": sum(1 for r in sub if r["hit"]),
                        "hit_rate": round(sum(1 for r in sub if r["hit"]) / max(1, len(sub)), 4)}
    per_target = {}
    for app, target in sorted({(r["app"], r["target"]) for r in rows_out}):
        sub = [r for r in rows_out if r["app"] == app and r["target"] == target]
        k = sum(1 for r in sub if r["hit"])
        per_target[f"{app}:{target}"] = {"n": len(sub), "hit": k,
                                        "hit_rate": round(k / max(1, len(sub)), 4),
                                        "target_met_2of3": bool(k >= 2),
                                        "gt": sub[0]["rect"]}
    targets_met = sum(1 for v in per_target.values() if v["target_met_2of3"])
    m740_live = {"strict": f"{data['total_trials_success']}/{data['total_trials']}",
                 "operational": f"{data['total_operational_complete']}/{data['total_trials']}",
                 "restored": f"{data['total_restored']}/{data['total_trials']}",
                 "targets_met": f"{data['targets_with_at_least_2_of_3_success']}/{len(per_target)}",
                 "guard_violations": data.get("guard_violations"),
                 "model_params": data["meta"].get("ensemble_params", 394720)}
    res = {"status": "ok",
           "meta": {"note": "M741 same-input local Qwen3-VL-8B-Instruct 4-bit NF4 zero-shot click baseline on M740 "
                            "63 saved base screenshots (6 apps / 21 targets x3 trials); 800x450 input downscale + "
                            "3.2x coord rescale; static single-step prompt (not live closed loop); 0 train/0 collect; "
                            "blocking-instrument for H' same-input comparison; 10^10 unavailable offline boundary",
                    "model": "Qwen3-VL-8B-Instruct 4-bit NF4 local cache (8B, not 10^10)",
                    "snap": snap, "load_seconds": load_s,
                    "n": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
                    "targets_met_2of3": targets_met, "n_targets": len(per_target),
                    "parse_fail_n": sum(1 for r in rows_out if r["xy"] is None),
                    "generation_seconds_sum": round(sum(r["gen_seconds"] for r in rows_out), 1),
                    "gen_seconds_median": round(float(np.median([r["gen_seconds"] for r in rows_out])), 2),
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "input_resize": [QW, QH], "coord_scale_to_screen": [sx, sy],
                    "m740_small_ensemble_live": m740_live,
                    "comparison_note": "same 63 M740 base screenshots/targets: Qwen 8B 4-bit static zero-shot "
                                       "vs 394,720-param M687+M698 ensemble live guarded loop; 10^10 untested"},
           "per_app": per_app, "per_target": per_target, "rows": rows_out,
           "verdict": "741-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: res["meta"][k] for k in
          ["n", "hit_n", "hit_rate", "targets_met_2of3", "n_targets", "parse_fail_n",
           "load_seconds", "gen_seconds_median", "elapsed_seconds"]}, ensure_ascii=False), flush=True)
    print("[per_app]", json.dumps(per_app, ensure_ascii=False), flush=True)
    print("[m740_live]", json.dumps(m740_live, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        res = {"status": "error", "error": repr(e), "verdict": "partial",
               "meta": {"note": "M741 Qwen3-VL-8B 4-bit same-input baseline failed; keep M667/M676 boundary"}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        raise
