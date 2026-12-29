"""M718: fixed live screenshot-only closed-loop pilot across 3 VLC old-vocab
menu targets (帮助/媒体/视图) x 3 trials: frozen M687 full-screen sliding
prediction -> click -> generic popup/pixel feedback -> Esc restore. Fixes M717
pixdiff PIL bug (pass numpy arrays), saves live screenshots. 0 training.
Prereg: results/paper/M718_PREREG.md.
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

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m717_live_screenshot_only_vlc_help as M717  # noqa: E402

OUT = ROOT / "results/computer_use/m718_live_screenshot_only_multitarget.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m717_scratch"
TARGETS = ["帮助(H) Alt+H", "媒体(M) Alt+M", "视图(I) Alt+I"]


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
    SCRATCH.mkdir(parents=True, exist_ok=True)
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
    for tg in TARGETS:
        assert tg in vmap, tg
    model = M687.GuiGroundV5(len(vocab)).to(dev)
    model.load_state_dict(ck["state_dict"])
    model.eval()
    all_rows = {}
    for ti_target, target in enumerate(TARGETS):
        wi = vmap[target]
        trows = []
        for ti in range(3):
            t_tr = time.time()
            proc = None
            row = {"target": target, "trial": ti + 1,
                   "task": "live screenshot-only VLC menu target click->popup/pixel feedback->Esc restore",
                   "success": False, "error": None}
            try:
                proc = subprocess.Popen([str(M.APPS["vlc"]), "--no-video", "--no-playlist-autostart"])
                hwnd = M.wait_hwnd(proc.pid, class_filter={"Qt5QWindowIcon"}, timeout=20)
                if hwnd is None:
                    row["error"] = "window_not_found"
                    trows.append(row)
                    continue
                h = hwnd[0]
                row["foreground_ok"] = M703.ensure_fg(h)
                if not row["foreground_ok"]:
                    row["error"] = "window_not_foreground"
                    trows.append(row)
                    continue
                time.sleep(1.5)
                base_shot = pyautogui.screenshot().convert("RGB")
                img_path = SCRATCH / f"m718_t{ti_target+1}_{target.split('(')[0]}_r{ti+1}.png"
                base_shot.save(img_path)
                row["screenshot"] = str(img_path.relative_to(ROOT)).replace("\\", "/")
                arr = np.asarray(base_shot)
                img_t = torch.from_numpy(arr.copy()).permute(2, 0, 1).contiguous()
                cands, _, _ = M247.capture_uia(M.wrap(h))
                gt = M.find_cand(cands, [target], {"MenuItem"})
                row["uia_gt_rect"] = None if gt is None else gt.get("rect")
                px, py, n_win, infer_sec, peak = M717.predict_word(model, img_t, wi, dev)
                row.update({"pred_xy": [round(px, 1), round(py, 1)], "n_windows": n_win,
                            "infer_seconds": infer_sec, "peak_logit": round(peak, 3)})
                if row["uia_gt_rect"] is not None:
                    gx, gy, gw, gh = row["uia_gt_rect"]
                    row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
                pyautogui.click(int(round(px)), int(round(py)))
                time.sleep(1.0)
                after_shot = pyautogui.screenshot().convert("RGB")
                row["pd_after"] = round(M247.pixdiff(np.asarray(after_shot), np.asarray(base_shot)), 5)
                pops = popup_windows(proc.pid, h)
                row["popup_windows"] = pops
                row["menu_opened_feedback"] = bool(len(pops) > 0 or row["pd_after"] > 0.01)
                pyautogui.press("esc")
                time.sleep(0.8)
                pops2 = popup_windows(proc.pid, h)
                restore_shot = pyautogui.screenshot().convert("RGB")
                row["pd_restore"] = round(M247.pixdiff(np.asarray(restore_shot), np.asarray(base_shot)), 5)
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
            trows.append(row)
            print(f"[{target} r{ti+1}/3] success={row['success']} err={row['error']} "
                  f"pred={row.get('pred_xy')} gt={row.get('uia_gt_rect')} in_gt={row.get('pred_in_gt_rect')} "
                  f"infer={row.get('infer_seconds')}s pd_after={row.get('pd_after')} "
                  f"popup={len(row.get('popup_windows') or [])} pd_r={row.get('pd_restore')} "
                  f"restored={row.get('restored')}", flush=True)
        all_rows[target] = trows
    summary = {}
    for target, rows in all_rows.items():
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        summary[target] = {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                           "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                           "pd_after": [r.get("pd_after") for r in rows],
                           "pd_restore": [r.get("pd_restore") for r in rows],
                           "infer_seconds": [r.get("infer_seconds") for r in rows],
                           "errors": [r.get("error") for r in rows]}
    ok_targets = sum(1 for t in summary if summary[t]["success"] >= 2)
    total_ok = sum(summary[t]["success"] for t in summary)
    total_n = sum(summary[t]["n"] for t in summary)
    res = {"status": "ok",
           "meta": {"note": "M718 fixed live screenshot-only closed-loop pilot (0 train/0 collect): 3 VLC old-vocab "
                            "menu targets (帮助/媒体/视图) x 3 trials; real 2560x1440 screenshot -> frozen M687 "
                            "GuiGroundV5 197,360-param full-screen sliding (512x288 stride 128x96 raw_max) -> click -> "
                            "generic popup window/pixel feedback (pixdiff numpy fix) -> Esc -> restore check; UIA only "
                            "for offline GT analysis; own VLC process cleaned; screenshots saved under m717_scratch",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 964,
                    "targets": TARGETS,
                    "cleanup": {"own_processes_only": True, "explorer_touched": False,
                                "gimp_qgis_touched": False, "vlc_config_modified": False}},
           "results": all_rows, "summary": summary,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "total_trials_success": total_ok, "total_trials": total_n,
           "verdict": "718-ok" if ok_targets >= 2 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/3 total={total_ok}/{total_n} "
          f"elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
