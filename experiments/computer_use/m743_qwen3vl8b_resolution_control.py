"""M743: Qwen3-VL-8B-Instruct 4-bit NF4 same-input 1600x900 resolution control
on the exact 63 M740 base screenshots (6 apps / 21 targets x3 trials).
Offline GPU inference only; 0 training/0 collection. Blocking-instrument
fairness control for the 800x450 downscale boundary.
Prereg: results/paper/M743_PREREG.md.
"""
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
M740_JSON = ROOT / "results/computer_use/m740_ensemble_full_suite_v6_guarded.json"
M741_JSON = ROOT / "results/computer_use/m741_qwen3vl8b_sameinput_m740_screens.json"
OUT = ROOT / "results/computer_use/m743_qwen3vl8b_1600x900_sameinput.json"
W, H = 2560, 1440
PRIMARY = (1600, 900)
FALLBACK = (1280, 720)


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

    def run_batch(QW, QH):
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
            print(f"[qwen {qi+1}/{len(items)}] ({QW}x{QH}) {it['app']}:{it['target']} r{it['trial']} "
                  f"hit={hit} xy={xy} orig={xy_orig} raw={gen.strip()[:40]!r} t={row['gen_seconds']}s", flush=True)
        return rows_out

    actual = PRIMARY
    fallback_used = False
    try:
        rows_out = run_batch(*PRIMARY)
    except Exception as e:
        msg = repr(e).lower()
        print(f"[primary {PRIMARY}] failed: {repr(e)}; trying fallback {FALLBACK}", flush=True)
        try:
            torch.cuda.empty_cache()
        except Exception:
            pass
        if "out of memory" not in msg and "cuda" not in msg:
            raise
        actual = FALLBACK
        fallback_used = True
        rows_out = run_batch(*FALLBACK)

    QW, QH = actual
    sx, sy = W / QW, H / QH
    n = len(rows_out)
    hits = sum(1 for r in rows_out if r["hit"])
    per_app = {}
    for app in sorted({r["app"] for r in rows_out}):
        sub = [r for r in rows_out if r["app"] == app]
        k = sum(1 for r in sub if r["hit"])
        per_app[app] = {"n": len(sub), "hit": k, "hit_rate": round(k / max(1, len(sub)), 4)}
    per_target = {}
    for app, target in sorted({(r["app"], r["target"]) for r in rows_out}):
        sub = [r for r in rows_out if r["app"] == app and r["target"] == target]
        k = sum(1 for r in sub if r["hit"])
        per_target[f"{app}:{target}"] = {"n": len(sub), "hit": k,
                                        "hit_rate": round(k / max(1, len(sub)), 4),
                                        "target_met_2of3": bool(k >= 2),
                                        "gt": sub[0]["rect"]}
    targets_met = sum(1 for v in per_target.values() if v["target_met_2of3"])
    m741_ref = None
    if M741_JSON.exists():
        m741 = json.loads(M741_JSON.read_text(encoding="utf-8"))
        m741_ref = {"input_resize": m741["meta"].get("input_resize"),
                    "hit": f"{m741['meta'].get('hit_n')}/{m741['meta'].get('n')}",
                    "hit_rate": m741["meta"].get("hit_rate"),
                    "targets_met_2of3": m741["meta"].get("targets_met_2of3")}
    m740_live = {"strict": f"{data['total_trials_success']}/{data['total_trials']}",
                 "operational": f"{data['total_operational_complete']}/{data['total_trials']}",
                 "restored": f"{data['total_restored']}/{data['total_trials']}",
                 "targets_met": f"{data['targets_with_at_least_2_of_3_success']}/{len(per_target)}",
                 "guard_violations": data.get("guard_violations"),
                 "model_params": data["meta"].get("ensemble_params", 394720)}
    res = {"status": "ok",
           "meta": {"note": "M743 Qwen3-VL-8B-Instruct 4-bit NF4 same-input resolution control on the exact 63 M740 "
                            "base screenshots (6 apps / 21 targets x3 trials): primary input 1600x900 (2x linear / 4x "
                            "pixels vs M741 800x450), fallback 1280x720 if CUDA OOM; same prompt/greedy max_new_tokens=12; "
                            "static single-step zero-shot (not live); 0 train/0 collect; blocking-instrument fairness "
                            "control for 800x450 downscale boundary; 10^10 unavailable offline boundary",
                    "model": "Qwen3-VL-8B-Instruct 4-bit NF4 local cache (8B, not 10^10)",
                    "snap": snap, "load_seconds": load_s,
                    "primary_input_resize": list(PRIMARY), "fallback_input_resize": list(FALLBACK),
                    "actual_input_resize": [QW, QH], "fallback_used": fallback_used,
                    "coord_scale_to_screen": [sx, sy],
                    "n": n, "hit_n": hits, "hit_rate": round(hits / max(1, n), 4),
                    "targets_met_2of3": targets_met, "n_targets": len(per_target),
                    "parse_fail_n": sum(1 for r in rows_out if r["xy"] is None),
                    "generation_seconds_sum": round(sum(r["gen_seconds"] for r in rows_out), 1),
                    "gen_seconds_median": round(float(np.median([r["gen_seconds"] for r in rows_out])), 2),
                    "elapsed_seconds": round(time.time() - t_all, 1),
                    "m741_800x450_reference": m741_ref,
                    "m740_small_ensemble_live": m740_live},
           "per_app": per_app, "per_target": per_target, "rows": rows_out,
           "verdict": "743-ok" if n == 63 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: res["meta"][k] for k in
          ["actual_input_resize", "fallback_used", "n", "hit_n", "hit_rate", "targets_met_2of3",
           "n_targets", "parse_fail_n", "load_seconds", "gen_seconds_median", "elapsed_seconds"]}, ensure_ascii=False),
          flush=True)
    print("[per_app]", json.dumps(per_app, ensure_ascii=False), flush=True)
    print("[m741_ref]", json.dumps(m741_ref, ensure_ascii=False), flush=True)
    print("[m740_live]", json.dumps(m740_live, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        res = {"status": "error", "error": repr(e), "verdict": "partial",
               "meta": {"note": "M743 Qwen3-VL-8B 4-bit 1600x900 resolution control failed; keep M741/M742 boundaries"}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        raise
