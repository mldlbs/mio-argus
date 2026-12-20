"""M388: Sprint 3D transition consistency audit on M386 pre/post pairs using M385 single-head model.

Prereg: results/paper/M388_PREREG.md
Read-only offline audit of M386 closed-loop manifest (28 action steps + 27 no-op transitions, 55 pre/post pairs)
with policy_single_head_m385.pt (PixelPolicyInkscapeXOnly). 0 training, 0 collection, no GUI.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402
from m376_train_inkscape_pixel_policy_v2 import IMG_W, IMG_H, signed_dose  # noqa: E402

MANIFEST = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/manifest.json"
CKPT = ROOT / "artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt"
OUT = ROOT / "results/computer_use/m388_transition_consistency_audit.json"


def load_tensor(p):
    im = Image.open(p).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def main():
    t0 = time.time()
    if not MANIFEST.exists():
        raise SystemExit(f"missing M386 manifest: {MANIFEST}")
    if not CKPT.exists():
        raise SystemExit(f"missing M385 checkpoint: {CKPT}")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    ck = torch.load(CKPT, map_location="cpu", weights_only=False)
    model = PixelPolicyInkscapeXOnly()
    model.load_state_dict(ck["state_dict"])
    model.eval()
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(dev)
    x_norm = float(ck.get("x_norm", 400.0))

    # collect transitions from selected tasks
    action_trans, noop_trans = [], []
    png_files = set()
    for t in man.get("tasks", []):
        if not t.get("selection", {}).get("selected"):
            continue
        tid = int(t["task"])
        tx = float(t["target_x"])
        for s in t.get("steps", []):
            if s.get("pre_png") and s.get("post_png"):
                action_trans.append({"task": tid, "target_x": tx, "kind": "action", **s})
                png_files.add(s["pre_png"]); png_files.add(s["post_png"])
        n = t.get("noop")
        if n and n.get("pre_png") and n.get("post_png"):
            noop_trans.append({"task": tid, "target_x": tx, "kind": "noop", **n})
            png_files.add(n["pre_png"]); png_files.add(n["post_png"])

    # gate: image integrity + pixel diffs
    bad = []
    pixel_diffs = {}
    for rel in sorted(png_files):
        p = ROOT / rel
        if not p.exists():
            bad.append({"png": rel, "error": "missing"})
            continue
        try:
            im = Image.open(p)
            a = np.asarray(im.convert("RGB"), dtype=np.float32)
            if im.size != (IMG_W, IMG_H) or float(a.mean(axis=2).std()) <= 1.0:
                bad.append({"png": rel, "size": list(im.size), "std": round(float(a.mean(axis=2).std()), 2)})
        except Exception as e:
            bad.append({"png": rel, "error": repr(e)})

    def pixel_diff(pre_rel, post_rel):
        a = np.asarray(Image.open(ROOT / pre_rel).convert("RGB"), dtype=np.float32)
        b = np.asarray(Image.open(ROOT / post_rel).convert("RGB"), dtype=np.float32)
        return round(float(np.abs(a - b).mean()), 4)

    # model inference
    def infer(rel, target_x):
        x = load_tensor(ROOT / rel).unsqueeze(0).to(dev)
        tf = torch.tensor([[target_x / 400.0]], dtype=torch.float32, device=dev)
        with torch.no_grad():
            px = model(x, tf)
        return float(px.item()) * x_norm

    rows_action = []
    for tr in action_trans:
        p_pre = infer(tr["pre_png"], tr["target_x"])
        p_post = infer(tr["post_png"], tr["target_x"])
        dx_actual = float(tr["dx_actual"])
        pred_delta = p_post - p_pre
        rows_action.append({
            "task": tr["task"], "step": tr["step"], "action_dir": tr["action_dir"], "action_d": tr["action_d"],
            "target_x": tr["target_x"], "x_before": float(tr["x_before"]), "x_after": float(tr["x_after"]),
            "dx_actual": dx_actual, "pred_x_pre": round(p_pre, 3), "pred_x_post": round(p_post, 3),
            "pred_delta": round(pred_delta, 3),
            "pre_err": round(abs(p_pre - float(tr["x_before"])), 3),
            "post_err": round(abs(p_post - float(tr["x_after"])), 3),
            "delta_abs_err": round(abs(pred_delta - dx_actual), 3),
            "sign_ok": bool((pred_delta > 0 and dx_actual > 0) or (pred_delta < 0 and dx_actual < 0)),
            "pixel_diff_mean_abs": pixel_diff(tr["pre_png"], tr["post_png"]),
        })
    rows_noop = []
    for tr in noop_trans:
        p_pre = infer(tr["pre_png"], tr["target_x"])
        p_post = infer(tr["post_png"], tr["target_x"])
        pred_delta = p_post - p_pre
        rows_noop.append({
            "task": tr["task"], "target_x": tr["target_x"], "x_before": float(tr["x_before"]),
            "x_after": float(tr["x_after"]), "dx_actual": float(tr.get("dx_actual", 0.0)),
            "pred_x_pre": round(p_pre, 3), "pred_x_post": round(p_post, 3),
            "pred_delta": round(pred_delta, 3),
            "abs_pred_delta": round(abs(pred_delta), 3),
            "delta_ok_le1": bool(abs(pred_delta) <= 1.0),
            "pixel_diff_mean_abs": pixel_diff(tr["pre_png"], tr["post_png"]),
        })

    # action metrics
    d_actual = np.array([r["dx_actual"] for r in rows_action], dtype=float)
    d_pred = np.array([r["pred_delta"] for r in rows_action], dtype=float)
    delta_mae = round(float(np.abs(d_pred - d_actual).mean()), 4) if len(rows_action) else None
    sign_agree = round(float(np.mean([r["sign_ok"] for r in rows_action])), 4) if rows_action else None
    if len(rows_action) > 1 and d_pred.std() > 1e-9 and d_actual.std() > 1e-9:
        pearson = round(float(np.corrcoef(d_pred, d_actual)[0, 1]), 4)
    else:
        pearson = None
    pre_mae = round(float(np.mean([r["pre_err"] for r in rows_action])), 4) if rows_action else None
    post_mae = round(float(np.mean([r["post_err"] for r in rows_action])), 4) if rows_action else None
    groups = {}
    for label, fn in (("dose_le3", lambda r: abs(r["action_d"]) <= 3),
                      ("dose_4_8", lambda r: 4 <= abs(r["action_d"]) <= 8),
                      ("dose_ge9", lambda r: abs(r["action_d"]) >= 9)):
        sub = [r for r in rows_action if fn(r)]
        if sub:
            groups[label] = {"n": len(sub),
                             "delta_mae": round(float(np.mean([r["delta_abs_err"] for r in sub])), 3),
                             "sign_agree": round(float(np.mean([r["sign_ok"] for r in sub])), 3)}
    # noop metrics
    noop_delta_ok_frac = round(float(np.mean([r["delta_ok_le1"] for r in rows_noop])), 4) if rows_noop else None
    noop_mean_abs_delta = round(float(np.mean([r["abs_pred_delta"] for r in rows_noop])), 4) if rows_noop else None
    # gate checks
    dx_exact_all = all(abs(float(s["dx_actual"]) - float(s["expected_dx"])) <= 0.01 for t in man["tasks"]
                       if t.get("selection", {}).get("selected") for s in t.get("steps", []))
    noop_dx_zero = all(abs(float(r["dx_actual"])) <= 0.01 for r in rows_noop)
    label_mismatch = 0
    for t in man["tasks"]:
        if not t.get("selection", {}).get("selected"):
            continue
        for s in t.get("steps", []):
            rec_signed = (1 if s["action_dir"] == "right" else -1) * int(s["action_d"])
            if abs(rec_signed * 2.0 - float(s["expected_dx"])) > 1e-9:
                label_mismatch += 1
    gate = {"n_png_checked": len(png_files), "bad_png_count": len(bad), "bad_png": bad[:5],
            "n_action_transitions": len(rows_action), "n_noop_transitions": len(rows_noop),
            "pre_post_complete": len(rows_action) == len(action_trans) and len(rows_noop) == len(noop_trans),
            "dx_exact_all": bool(dx_exact_all), "noop_dx_zero": bool(noop_dx_zero),
            "label_mismatches": label_mismatch}
    gate_ok = (len(bad) == 0 and len(rows_action) == len(action_trans) and len(rows_noop) == len(noop_trans)
               and dx_exact_all and noop_dx_zero and label_mismatch == 0 and len(rows_action) > 0 and len(rows_noop) > 0)
    if (sign_agree is not None and sign_agree >= 0.70 and delta_mae is not None and delta_mae <= 3.0
            and noop_delta_ok_frac is not None and noop_delta_ok_frac >= 0.80):
        signal = "signal-positive"
    elif ((sign_agree is not None and sign_agree >= 0.50) or (delta_mae is not None and delta_mae <= 6.0)
          or (noop_delta_ok_frac is not None and noop_delta_ok_frac >= 0.50)):
        signal = "signal-partial"
    else:
        signal = "signal-fail"
    res = {
        "status": "ok",
        "meta": {"note": "M388 Sprint 3D transition consistency audit on M386 55 pre/post pairs using M385 "
                         "single-head model; 0 training, 0 collection, no GUI",
                 "seconds": round(time.time() - t0, 1), "checkpoint": str(CKPT.relative_to(ROOT)).replace("\\", "/"),
                 "x_norm": x_norm},
        "gate": gate, "audit_ok": bool(gate_ok),
        "action_metrics": {"n": len(rows_action), "x_mae_pre_units": pre_mae, "x_mae_post_units": post_mae,
                           "delta_mae_units": delta_mae, "sign_agreement": sign_agree, "pearson_r": pearson,
                           "groups": groups, "rows": rows_action},
        "noop_metrics": {"n": len(rows_noop), "abs_pred_delta_le1_frac": noop_delta_ok_frac,
                         "mean_abs_pred_delta": noop_mean_abs_delta,
                         "mean_pixel_diff": round(float(np.mean([r["pixel_diff_mean_abs"] for r in rows_noop])), 4) if rows_noop else None,
                         "rows": rows_noop},
        "signal": signal,
        "verdict": "audit-ok" if gate_ok else "audit-fail",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "signal", signal, flush=True)
    print("[gate]", json.dumps(gate), flush=True)
    print(f"[action] n={len(rows_action)} pre_mae={pre_mae} post_mae={post_mae} delta_mae={delta_mae} "
          f"sign_agree={sign_agree} pearson={pearson} groups={groups}", flush=True)
    print(f"[noop] n={len(rows_noop)} delta_le1_frac={noop_delta_ok_frac} mean_abs_delta={noop_mean_abs_delta} "
          f"mean_pixel_diff={res['noop_metrics']['mean_pixel_diff']}", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
