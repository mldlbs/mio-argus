"""M502: read-only offline diagnosis of Scribus right-boundary/overshoot failure pattern on existing
collection PNGs (artifacts/computer_use/m5v/sprint3_scribus_v1) with best checkpoint
scribus_v1_dense_wd01_bestlr_bs64_m451.pt. Prereg: results/paper/M502_PREREG.md. 0 train, 0 collect, no app launches.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
import torch  # noqa: E402
from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly, load_img  # noqa: E402

MAN = ROOT / "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt"
OUT = ROOT / "results/computer_use/m502_scribus_right_boundary_diagnosis.json"
STEP = 1.0
MAX_KEYS = 15
X_NORM = 400.0
X_MIN, X_MAX = 12.0, 236.0


def dose_for(target_x, x_cur):
    d = int(round((target_x - x_cur) / STEP))
    return int(max(-MAX_KEYS, min(MAX_KEYS, d)))


def sign(v):
    return 1 if v > 0 else (-1 if v < 0 else 0)


def agg(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    x_bias = [r["pred_x"] - r["x_before"] for r in rows]
    x_err = [abs(v) for v in x_bias]
    exact = sum(1 for r in rows if r["pred_dose"] == r["true_dose"]) / n
    hit1 = sum(1 for r in rows if abs(r["pred_dose"] - r["true_dose"]) <= 1) / n
    mae = sum(abs(r["pred_dose"] - r["true_dose"]) for r in rows) / n
    dirn = sum(1 for r in rows if sign(r["pred_dose"]) == sign(r["true_dose"])) / n
    out = {"n": n, "x_bias_mean": round(sum(x_bias) / n, 3), "x_mae": round(sum(x_err) / n, 3),
           "dose_exact": round(exact, 4), "dose_hit1": round(hit1, 4), "mae_keys": round(mae, 4),
           "sign_acc": round(dirn, 4)}
    neg = [r for r in rows if r["true_dose"] < 0]
    pos = [r for r in rows if r["true_dose"] > 0]
    if neg:
        out["true_neg_n"] = len(neg)
        out["true_neg_sign_acc"] = round(sum(1 for r in neg if r["pred_dose"] < 0) / len(neg), 4)
    if pos:
        out["true_pos_n"] = len(pos)
        out["true_pos_sign_acc"] = round(sum(1 for r in pos if r["pred_dose"] > 0) / len(pos), 4)
    past = [r for r in rows if r["x_before"] > r["target_x"]]
    if past:
        out["past_target_n"] = len(past)
        out["past_target_sign_acc"] = round(sum(1 for r in past if r["pred_dose"] < 0) / len(past), 4)
    return out


def bin_of(x):
    if x < 120:
        return "lt120"
    if x < 160:
        return "120_160"
    if x < 190:
        return "160_190"
    return "ge190"


def main():
    t_all = time.time()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    model = model.to(dev)
    x_norm = float(ck.get("x_norm", X_NORM))
    man = json.loads(MAN.read_text(encoding="utf-8"))
    print(f"[ckpt] {CKPT.name} params={sum(p.numel() for p in model.parameters())} x_norm={x_norm}", flush=True)
    img_cache = {}

    def get_img(p):
        if p not in img_cache:
            img_cache[p] = load_img(ROOT / p)
        return img_cache[p]

    steps = []
    for t in man.get("tasks", []):
        tid = int(t.get("task", 0))
        valid = bool(t.get("reset_ok") and t.get("selection", {}).get("selected")
                     and t.get("success") and t.get("error") is None)
        for st in t.get("steps", []):
            png = st.get("png")
            xb = st.get("x_before") if st.get("x_before") is not None else t.get("start_x")
            tgt = st.get("target_x") if st.get("target_x") is not None else t.get("target_x")
            if not png or xb is None or tgt is None or not (ROOT / png).exists():
                continue
            steps.append({"task": tid, "step": int(st.get("step", 0)), "png": png,
                          "x_before": float(xb), "target_x": float(tgt), "valid_task": valid})
    print(f"[steps] existing png steps={len(steps)} valid={sum(1 for s in steps if s['valid_task'])}", flush=True)

    eval_rows = []
    probe_rows = []
    with torch.no_grad():
        for s in steps:
            im = get_img(s["png"]).unsqueeze(0).to(dev)
            # 1) original target prediction
            tf = torch.tensor([[s["target_x"] / x_norm]], dtype=torch.float32, device=dev)
            pred_x = float(model(im, tf).item()) * x_norm
            pred_d = dose_for(s["target_x"], pred_x)
            true_d = dose_for(s["target_x"], s["x_before"])
            rows = {"task": s["task"], "step": s["step"], "x_before": s["x_before"],
                    "target_x": s["target_x"], "valid_task": s["valid_task"],
                    "pred_x": round(pred_x, 3), "pred_dose": pred_d, "true_dose": true_d,
                    "x_bias": round(pred_x - s["x_before"], 3),
                    "x_bin": bin_of(s["x_before"]),
                    "near_right": bool(s["x_before"] >= 190.0),
                    "past_target": bool(s["x_before"] > s["target_x"])}
            eval_rows.append(rows)
            # 2) synthetic target probe around x_before on every existing png
            for delta in (-6.0, -2.0, 2.0, 6.0):
                tgt = s["x_before"] + delta
                if not (X_MIN <= tgt <= X_MAX):
                    continue
                tf2 = torch.tensor([[tgt / x_norm]], dtype=torch.float32, device=dev)
                px2 = float(model(im, tf2).item()) * x_norm
                pd2 = dose_for(tgt, px2)
                td2 = dose_for(tgt, s["x_before"])
                probe_rows.append({"task": s["task"], "step": s["step"], "x_before": s["x_before"],
                                   "target_x": tgt, "delta": delta, "valid_task": s["valid_task"],
                                   "pred_x": round(px2, 3), "pred_dose": pd2, "true_dose": td2,
                                   "x_bias": round(px2 - s["x_before"], 3),
                                   "x_bin": bin_of(s["x_before"]),
                                   "near_right": bool(s["x_before"] >= 190.0)})
    by_bin = {b: agg([r for r in eval_rows if r["x_bin"] == b]) for b in ("lt120", "120_160", "160_190", "ge190")}
    near = [r for r in eval_rows if r["near_right"]]
    rest = [r for r in eval_rows if not r["near_right"]]
    past = [r for r in eval_rows if r["past_target"]]
    probe_nr = [r for r in probe_rows if r["near_right"]]
    probe_rest = [r for r in probe_rows if not r["near_right"]]
    probe_neg_nr = [r for r in probe_nr if r["true_dose"] < 0]
    probe_neg_rest = [r for r in probe_rest if r["true_dose"] < 0]

    def probe_summary(rows):
        if not rows:
            return {"n": 0}
        return {"n": len(rows),
                "x_bias_mean": round(sum(r["x_bias"] for r in rows) / len(rows), 3),
                "x_mae": round(sum(abs(r["x_bias"]) for r in rows) / len(rows), 3),
                "sign_acc": round(sum(1 for r in rows if sign(r["pred_dose"]) == sign(r["true_dose"])) / len(rows), 4),
                "mae_keys": round(sum(abs(r["pred_dose"] - r["true_dose"]) for r in rows) / len(rows), 3)}

    res = {"status": "ok",
           "meta": {"note": "M502 read-only offline diagnosis of Scribus right-boundary/overshoot failure pattern on "
                            "existing sprint3_scribus_v1 collection PNGs with best checkpoint "
                            "scribus_v1_dense_wd01_bestlr_bs64_m451.pt; 0 train/0 collect/no app launches",
                    "ckpt": CKPT.name, "ckpt_version": ck.get("version"), "x_norm": x_norm,
                    "seconds": round(time.time() - t_all, 1), "n_steps": len(steps)},
           "rows_orig_target": eval_rows,
           "summary": {
               "orig_target_all": agg(eval_rows),
               "orig_target_by_x_bin": by_bin,
               "orig_target_near_right_ge190": agg(near),
               "orig_target_rest_lt190": agg(rest),
               "orig_target_past_target_steps": {"n": len(past), "rows": past},
               "probe_all": probe_summary(probe_rows),
               "probe_near_right_ge190": probe_summary(probe_nr),
               "probe_rest_lt190": probe_summary(probe_rest),
               "probe_true_negative_near_right_ge190": probe_summary(probe_neg_nr),
               "probe_true_negative_rest_lt190": probe_summary(probe_neg_rest),
               "probe_true_negative_near_right_sign_acc": (
                   round(sum(1 for r in probe_neg_nr if r["pred_dose"] < 0) / len(probe_neg_nr), 4)
                   if probe_neg_nr else None),
               "probe_true_negative_rest_sign_acc": (
                   round(sum(1 for r in probe_neg_rest if r["pred_dose"] < 0) / len(probe_neg_rest), 4)
                   if probe_neg_rest else None),
           },
           "verdict": "502-diagnosis-ok" if len(steps) >= 30 and near else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps({k: v for k, v in res["summary"].items() if k != "orig_target_past_target_steps"},
                                  ensure_ascii=False), flush=True)
    print("[past_n]", len(past), flush=True)
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
