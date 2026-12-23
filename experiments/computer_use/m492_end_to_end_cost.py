"""M492: read-only end-to-end live task cost decomposition from completed M454-M458 / M397-M424 JSONs + M460 forward cost.

Prereg: results/paper/M492_PREREG.md. 0 train, 0 collect, no app launches.
"""
import json
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m492_end_to_end_cost.json"
M460 = ROOT / "results/computer_use/m460_final_inference_cost.json"

BEST = {
    "inkscape_v7": {"m458": "results/computer_use/m458_inkscape_best_live_eval.json"},
    "scribus_v1": {"m455": "results/computer_use/m455_scribus_best_live_eval.json"},
    "blender_v1": {"m457": "results/computer_use/m457_blender_best_live_retry.json",
                   "m456_fail": "results/computer_use/m456_blender_best_live_eval.json"},
    "gimp_v1": {"m454": "results/computer_use/m454_gimp_best_live_eval.json"},
}
V1 = {
    "inkscape_v7": ["m397_live_v7_explicit_fullscreen_eval.json",
                    "m398_live_v7_explicit_fullscreen_replication.json",
                    "m399_live_v7_near_target_eval.json"],
    "scribus_v1": ["m406_scribus_policy_v1_live_eval.json",
                   "m407_scribus_policy_v1_near_target_live_eval.json",
                   "m408_scribus_policy_v1_mixed_offset_live_replication.json"],
    "blender_v1": ["m413_blender_policy_v1_live_eval.json",
                   "m414_blender_policy_v1_live_replication.json"],
    "gimp_v1": ["m422_gimp_policy_v1_live_eval.json",
                "m423_gimp_policy_v1_live_replication.json",
                "m424_gimp_policy_v1_near_target_live.json"],
}
CKPT_NAMES = {
    "inkscape_v7": "inkscape_v7_m451_bs32",
    "scribus_v1": "scribus_v1_m451_bs64",
    "blender_v1": "blender_v1_m447",
    "gimp_v1": "gimp_v1_m450_s2",
}


def load(p):
    fp = ROOT / p
    if not fp.exists():
        return None
    return json.loads(fp.read_text(encoding="utf-8"))


def main():
    m460 = load("results/computer_use/m460_final_inference_cost.json") or {}
    fwd_ms = {}
    for name, pol in m460.get("policies", {}).items():
        fwd_ms[name] = pol.get("batch1", {}).get("cuda", {}).get("median_ms")
    cats = {}
    for cat, entries in BEST.items():
        best_rows = []
        for tag, path in entries.items():
            r = load(path)
            if not r:
                continue
            meta, summ = r.get("meta", {}), r.get("summary", {})
            n, sec = summ.get("n"), meta.get("seconds")
            steps = summ.get("total_steps")
            best_rows.append({"file": path, "tag": tag, "n": n, "seconds": sec, "total_steps": steps,
                              "per_task_s": round(sec / n, 2) if n and sec else None,
                              "per_step_s": round(sec / steps, 3) if steps and sec else None,
                              "verdict": summ.get("verdict"), "success": summ.get("success")})
        v1_rows = []
        for fname in V1[cat]:
            r = load("results/computer_use/" + fname)
            if not r:
                continue
            meta, summ = r.get("meta", {}), r.get("summary", {})
            n, sec = summ.get("n"), meta.get("seconds")
            steps = summ.get("total_steps")
            v1_rows.append({"file": fname, "n": n, "seconds": sec, "total_steps": steps,
                            "per_task_s": round(sec / n, 2) if n and sec else None,
                            "per_step_s": round(sec / steps, 3) if steps and sec else None,
                            "verdict": summ.get("verdict")})
        good_best = [b for b in best_rows if b["tag"] not in ("m456_fail",) and b["per_task_s"] is not None]
        primary = good_best[0] if good_best else None
        f = fwd_ms.get(CKPT_NAMES[cat])
        fwd_per_task_ms = None
        fwd_share_pct = None
        if primary and f and primary["total_steps"]:
            steps_per_task = primary["total_steps"] / primary["n"]
            fwd_per_task_ms = round(f * steps_per_task, 4)
            fwd_share_pct = round(100.0 * (fwd_per_task_ms / 1000.0) / primary["per_task_s"], 5)
        cats[cat] = {"best_checkpoint_live": best_rows, "v1_live": v1_rows,
                     "primary_best": primary, "forward_gpu_median_ms": f,
                     "forward_per_task_ms_est": fwd_per_task_ms,
                     "forward_share_pct_of_e2e": fwd_share_pct}
    per_task_best = {c: cats[c]["primary_best"]["per_task_s"] for c in cats if cats[c]["primary_best"]}
    per_task_v1 = {c: [r["per_task_s"] for r in cats[c]["v1_live"] if r["per_task_s"] is not None] for c in cats}
    base_8b_task_s = 12.5
    base_8b_call_ms = 19089.0
    res = {"status": "ok",
           "meta": {"note": "M492 read-only end-to-end live task cost decomposition from completed M454-M458 and "
                            "M397-M424 live eval JSONs (meta.seconds / summary.n) + M460 forward-only medians; no new "
                            "live runs, no model inference, 0 train/0 collect",
                    "source_note": "per-task seconds = whole live-eval script wall seconds / n tasks (includes "
                                   "generation, app launch, focus, screenshot capture, model forward, key actions, "
                                   "Ctrl+S waits, headless verification and cleanup); 8B baselines are from earlier "
                                   "different task/config (M5_LATENCY 12.5 s/task; M135 slow-arm 19,089 ms/call)"},
           "categories": cats,
           "summary": {
               "best_ckpt_per_task_s": per_task_best,
               "v1_per_task_s_by_category": per_task_v1,
               "forward_only_gpu_ms": fwd_ms,
               "forward_share_pct_range": [min(v for v in (cats[c]["forward_share_pct_of_e2e"] for c in cats) if v is not None),
                                            max(v for v in (cats[c]["forward_share_pct_of_e2e"] for c in cats) if v is not None)],
               "vs_8b_task_12_5s_ratio": {c: round(per_task_best[c] / base_8b_task_s, 2) for c in per_task_best},
               "vs_8b_call_19_089s_ratio": {c: round(per_task_best[c] / (base_8b_call_ms / 1000.0), 2) for c in per_task_best},
               "conclusion": "End-to-end per-task wall costs 12.92-41.85s (best checkpoints) vs forward-only 0.38-0.49ms; "
                             "forward is ~0.001-0.005% of end-to-end. Against 8B baselines (12.5s/task; 19.089s/call) "
                             "end-to-end is same order (0.68-3.35x), NOT 1/100. The 39k-50k x advantage holds only for "
                             "model forward, not end-to-end task time.",
           },
           "verdict": "492-measurement-ok"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
