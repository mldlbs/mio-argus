"""M717: live screenshot-only closed-loop pilot: VLC main window real screenshot
-> frozen M687 full-screen sliding prediction for target 帮助(H) Alt+H -> click
-> generic popup/pixel feedback -> Esc restore. No UIA at decision time.
0 training, desktop live, 3 trials. Prereg: results/paper/M717_PREREG.md.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np
import pyautogui  # noqa: E402
import torch  # noqa: E402
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m673_noncanvas_office_browser as M673  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m717_live_screenshot_only_vlc_help.json"
TARGET_LABEL = "帮助(H) Alt+H"
W0, H0 = 2560, 1440
CW, CH = 512, 288
CELL = 4
GW, GH = W0 // CELL, H0 // CELL


def predict_word(model, img_t, wi, dev, stride_x=128, stride_y=96, bs=64):
    t0 = time.time()
    heat = np.full((GH, GW), -1e9, dtype=np.float32)
    positions = [(x, y) for y in range(0, H0 - CH + 1, stride_y) for x in range(0, W0 - CW + 1, stride_x)]
    with torch.no_grad():
        for i in range(0, len(positions), bs):
            chunk = positions[i:i + bs]
            xs = [img_t[:, y:y + CH, x:x + CW] for x, y in chunk]
            xb = M687.norm(torch.stack(xs)).to(dev)
            logits = model(xb)[:, wi].cpu().numpy()  # [B,72,128]
            for b, (x, y) in enumerate(chunk):
                gx, gy = x // CELL, y // CELL
                sl = np.s_[gy:gy + 72, gx:gx + 128]
                np.maximum(heat[sl], logits[b], out=heat[sl])
    gi = int(np.argmax(heat))
    row_, col_ = divmod(gi, GW)
    px = (col_ + 0.5) * CELL
    py = (row_ + 0.5) * CELL
    return float(px), float(py), len(positions), round(time.time() - t0, 2), float(heat.max())


def popup_windows(pid, main_h):
    out = []
    for h, t, c in M.hwnds_for(pid):
        if h == main_h or not win32gui.IsWindowVisible(h):
            continue
        if "qt5qwindowpopup" in (c or "").lower():
            out.append({"hwnd": h, "title": t, "class": c})
    return out


def main():
    t_all = time.time()
    try:
        shot = pyautogui.screenshot()
        print(f"[desktop] OK {shot.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial"}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck = torch.load(str(M691.CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    assert TARGET_LABEL in vmap, TARGET_LABEL
    wi = vmap[TARGET_LABEL]
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    print(f"[model] M687 params={sum(p.numel() for p in model.parameters())} target={TARGET_LABEL!r} wi={wi}", flush=True)
    rows = []
    for ti in range(3):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1,
               "task": "live screenshot-only: VLC main real screenshot -> frozen M687 full-screen sliding target 帮助(H) Alt+H -> click -> generic feedback popup/pixel -> Esc restore",
               "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h = hwnd[0]
            row["foreground_ok"] = M703.ensure_fg(h)
            if not row["foreground_ok"]:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            time.sleep(1.5)
            base_shot = pyautogui.screenshot().convert("RGB")
            arr = np.asarray(base_shot)
            img_t = torch.from_numpy(arr.copy()).permute(2, 0, 1).contiguous()
            # UIA only for offline GT analysis (not used for prediction)
            cands, _, _ = M247.capture_uia(M.wrap(h))
            gt = M.find_cand(cands, [TARGET_LABEL], {"MenuItem"})
            row["uia_gt_rect"] = None if gt is None else gt.get("rect")
            px, py, n_win, infer_sec, peak = predict_word(model, img_t, wi, dev)
            row.update({"pred_xy": [round(px, 1), round(py, 1)], "n_windows": n_win,
                        "infer_seconds": infer_sec, "peak_logit": round(peak, 3)})
            if row["uia_gt_rect"] is not None:
                gx, gy, gw, gh = row["uia_gt_rect"]
                row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
            pyautogui.click(int(round(px)), int(round(py)))
            time.sleep(1.0)
            after_shot = pyautogui.screenshot().convert("RGB")
            row["pd_after"] = round(M247.pixdiff(after_shot, base_shot), 5)
            pops = popup_windows(proc.pid, h)
            row["popup_windows"] = pops
            row["menu_opened_feedback"] = bool(len(pops) > 0 or row["pd_after"] > 0.01)
            pyautogui.press("esc")
            time.sleep(0.8)
            pops2 = popup_windows(proc.pid, h)
            restore_shot = pyautogui.screenshot().convert("RGB")
            row["pd_restore"] = round(M247.pixdiff(restore_shot, base_shot), 5)
            row["popup_after_esc"] = len(pops2)
            row["restored"] = bool(len(pops2) == 0 and row["pd_restore"] < 0.05)
            row["success"] = bool(row["menu_opened_feedback"] and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                M.kill_tree(proc.pid)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[vlc-help trial {ti+1}/3] success={row['success']} error={row['error']} "
              f"pred={row.get('pred_xy')} gt={row.get('uia_gt_rect')} in_gt={row.get('pred_in_gt_rect')} "
              f"infer={row.get('infer_seconds')}s pd_after={row.get('pd_after')} "
              f"popup={len(row.get('popup_windows') or [])} pd_r={row.get('pd_restore')} "
              f"restored={row.get('restored')} sec={row['trial_seconds']}", flush=True)
    n = len(rows)
    ok = sum(1 for r in rows if r.get("success"))
    res = {"status": "ok",
           "meta": {"note": "M717 live screenshot-only closed-loop pilot (0 train/0 collect): real 2560x1440 "
                            "screenshot of VLC main window -> frozen M687 GuiGroundV5 197,360 params full-screen "
                            "sliding (512x288 stride 128x96 raw_max) target 帮助(H) Alt+H predicted click -> real "
                            "pyautogui click -> generic feedback popup window/pixel change -> Esc -> restore "
                            "check; UIA captured only for offline GT analysis; own VLC process cleaned",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 963,
                    "target_label": TARGET_LABEL, "model_params": sum(p.numel() for p in model.parameters()),
                    "cleanup": {"own_processes_only": True, "explorer_touched": False,
                                "gimp_qgis_touched": False, "vlc_config_modified": False}},
           "results": rows,
           "summary": {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                       "errors": [r.get("error") for r in rows],
                       "pred_in_gt_rect": [r.get("pred_in_gt_rect") for r in rows],
                       "pd_after": [r.get("pd_after") for r in rows],
                       "pd_restore": [r.get("pd_restore") for r in rows],
                       "infer_seconds": [r.get("infer_seconds") for r in rows]},
           "verdict": "717-ok" if ok >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
