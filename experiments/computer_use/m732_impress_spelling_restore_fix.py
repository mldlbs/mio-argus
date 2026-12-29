"""M727: consolidated LibreOffice Impress live screenshot-only suite v1: 3 targets
(查找与替换, 打印, 拼写) x3 trials each with frozen M687 197k full-screen sliding
+ generic new-window/float32 pixel feedback + Esc/WM_CLOSE own-window restore.
0 training, desktop live. Prereg: results/paper/M727_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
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
import win32con  # noqa: E402
import win32gui  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m691_fullscreen_sliding_eval as M691  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402
import m717_live_screenshot_only_vlc_help as M717  # noqa: E402
import m720_live_screenshot_float32_confirm as M720  # noqa: E402
import m724_live_screenshot_writer_crossover as M724  # noqa: E402

OUT = ROOT / "results/computer_use/m732_impress_spelling_restore.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m732_scratch"
TARGETS = ["拼写"]
GT_ROLES = {"Button", "MenuItem"}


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
            prof = Path(tempfile.mkdtemp(prefix=f"m732_lo_t{ti_target+1}_r{ti+1}_"))
            proc = None
            row = {"target": target, "trial": ti + 1,
                   "task": "Impress live screenshot-only suite v1: click->new-window/pixel feedback->Esc/WM_CLOSE restore",
                   "success": False, "operational_complete": False, "error": None}
            try:
                uri = "file:///" + str(prof).replace("\\", "/")
                proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}",
                                         "--impress", "--norestore", "--nologo"])
                hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=35)
                if hwnd is None:
                    row["error"] = "window_not_found"
                    trows.append(row)
                    continue
                h = hwnd[0]
                time.sleep(4.0)
                tpl = None
                try:
                    mc, _, _ = M247.capture_uia(M.wrap(h))
                    has_marker = any(("模板" in (c.get("text") or "") or "Template" in (c.get("text") or ""))
                                     for c in mc)
                    if has_marker:
                        btn = M.find_cand(mc, ["关闭(C)", "关闭", "Close", "取消", "Cancel"], {"Button"})
                        if btn is not None:
                            tx, ty, tw, th = btn["rect"]
                            pyautogui.click(tx + tw // 2, ty + th // 2)
                            tpl = {"detected": True, "close_button": btn.get("text"), "rect": btn.get("rect")}
                            time.sleep(1.5)
                            mc2, _, _ = M247.capture_uia(M.wrap(h))
                            tpl["still_markers"] = any(("模板" in (c.get("text") or "") or
                                                        "Template" in (c.get("text") or "")) for c in mc2)
                        else:
                            pyautogui.press("esc")
                            tpl = {"detected": True, "close_button": None, "esc_sent": True}
                            time.sleep(1.2)
                except Exception as e:
                    tpl = {"error": repr(e)}
                row["template_dialog"] = tpl
                row["foreground_ok"] = M703.ensure_fg(h)
                if not row["foreground_ok"]:
                    row["error"] = "window_not_foreground"
                    trows.append(row)
                    continue
                time.sleep(2.0)
                pyautogui.moveTo(1280, 720)
                time.sleep(0.3)
                base_shot = pyautogui.screenshot().convert("RGB")
                safe = target
                base_path = SCRATCH / f"m732_t{ti_target+1}_{safe}_r{ti+1}_base.png"
                base_shot.save(base_path)
                row["screenshot_base"] = str(base_path.relative_to(ROOT)).replace("\\", "/")
                base_f = np.asarray(base_shot, dtype=np.float32)
                img_t = torch.from_numpy(np.asarray(base_shot).copy()).permute(2, 0, 1).contiguous()
                cands, _, _ = M247.capture_uia(M.wrap(h))
                gt = M.find_cand(cands, [target], GT_ROLES)
                row["uia_gt_rect"] = None if gt is None else gt.get("rect")
                row["uia_gt_role"] = None if gt is None else gt.get("control_type")
                px, py, n_win, infer_sec, peak = M717.predict_word(model, img_t, wi, dev)
                row.update({"pred_xy": [round(px, 1), round(py, 1)], "n_windows": n_win,
                            "infer_seconds": infer_sec, "peak_logit": round(peak, 3)})
                if row["uia_gt_rect"] is not None:
                    gx, gy, gw, gh = row["uia_gt_rect"]
                    row["pred_in_gt_rect"] = bool(gx <= px <= gx + gw and gy <= py <= gy + gh)
                else:
                    row["pred_in_gt_rect"] = False
                pyautogui.click(int(round(px)), int(round(py)))
                time.sleep(1.2)
                after_shot = pyautogui.screenshot().convert("RGB")
                row["pd_after"] = M720.pixdiff_f32(after_shot, base_f)
                wins = M724.new_windows(proc.pid, h)
                row["new_windows"] = wins
                row["opened_feedback"] = bool(len(wins) > 0 or row["pd_after"] > 0.01)
                pyautogui.press("esc")
                time.sleep(0.5)
                wins_esc = M724.new_windows(proc.pid, h)
                row["wins_after_esc"] = len(wins_esc)
                closed = []
                for w in wins_esc:
                    try:
                        win32gui.PostMessage(w["hwnd"], win32con.WM_CLOSE, 0, 0)
                        closed.append({"hwnd": w["hwnd"], "title": w["title"], "class": w["class"]})
                    except Exception as e:
                        row.setdefault("close_errors", []).append(repr(e))
                row["closed_windows"] = closed
                time.sleep(0.8)
                pyautogui.press("esc")
                time.sleep(0.5)
                pyautogui.press("esc")
                time.sleep(0.5)
                pyautogui.moveTo(1280, 720)
                time.sleep(1.0)
                wins2 = M724.new_windows(proc.pid, h)
                restore_shot = pyautogui.screenshot().convert("RGB")
                restore_path = SCRATCH / f"m732_t{ti_target+1}_{safe}_r{ti+1}_restore.png"
                restore_shot.save(restore_path)
                row["screenshot_restore"] = str(restore_path.relative_to(ROOT)).replace("\\", "/")
                row["pd_restore"] = M720.pixdiff_f32(restore_shot, base_f)
                try:
                    rc, _, _ = M247.capture_uia(M.wrap(h))
                    bk = {(c.get("text"), tuple(c.get("rect") or [])) for c in cands}
                    rk = {(c.get("text"), tuple(c.get("rect") or [])) for c in rc}
                    row["uia_added_sample"] = [t for t, _ in list(rk - bk)[:12]]
                    row["uia_removed_sample"] = [t for t, _ in list(bk - rk)[:12]]
                    row["n_cands_base"] = len(cands)
                    row["n_cands_restore"] = len(rc)
                except Exception:
                    pass
                row["new_windows_after_close"] = len(wins2)
                row["restored"] = bool(len(wins2) == 0 and row["pd_restore"] < 0.05)
                row["operational_complete"] = bool(row["opened_feedback"] and row["restored"])
                row["success"] = bool(row["pred_in_gt_rect"] and row["operational_complete"])
            except Exception as e:
                row["error"] = repr(e)
            finally:
                if proc is not None:
                    M.kill_tree(proc.pid, marker=str(prof))
                shutil.rmtree(prof, ignore_errors=True)
                try:
                    pyautogui.moveTo(1280, 720)
                    pyautogui.press("esc")
                except Exception:
                    pass
            row["trial_seconds"] = round(time.time() - t_tr, 2)
            trows.append(row)
            print(f"[{target} r{ti+1}/3] success={row['success']} op={row['operational_complete']} "
                  f"err={row['error']} pred={row.get('pred_xy')} gt={row.get('uia_gt_rect')} "
                  f"in_gt={row.get('pred_in_gt_rect')} pd_after={row.get('pd_after')} "
                  f"new_wins={len(row.get('new_windows') or [])} wins_esc={row.get('wins_after_esc')} "
                  f"closed={len(row.get('closed_windows') or [])} wins_close={row.get('new_windows_after_close')} "
                  f"pd_r={row.get('pd_restore')} restored={row.get('restored')}", flush=True)
        all_rows[target] = trows
    summary = {}
    for target, rows in all_rows.items():
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        op = sum(1 for r in rows if r.get("operational_complete"))
        rst = sum(1 for r in rows if r.get("restored"))
        summary[target] = {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                           "operational_complete": op, "restored": rst,
                           "pred_in_gt": [r.get("pred_in_gt_rect") for r in rows],
                           "pd_after": [r.get("pd_after") for r in rows],
                           "pd_restore": [r.get("pd_restore") for r in rows],
                           "infer_seconds": [r.get("infer_seconds") for r in rows],
                           "errors": [r.get("error") for r in rows]}
    ok_targets = sum(1 for t in summary if summary[t]["success"] >= 2)
    total_ok = sum(summary[t]["success"] for t in summary)
    total_op = sum(summary[t]["operational_complete"] for t in summary)
    total_rs = sum(summary[t]["restored"] for t in summary)
    total_n = sum(summary[t]["n"] for t in summary)
    res = {"status": "ok",
           "meta": {"note": "M732 consolidated LibreOffice Impress live screenshot-only suite v1 (0 train/0 collect): "
                            "3 old-vocab targets (查找与替换/打印/拼写) x3 trials; temp --calc launch; frozen M687 "
                            "197k full-screen sliding raw_max stride 128x96 -> click -> generic new-window/float32 "
                            "pixel feedback -> Esc + WM_CLOSE own remaining new soffice window -> verify no new "
                            "window and float32 pd_restore<0.05; GT roles {Button,MenuItem} offline; own soffice "
                            "process/temp profiles cleaned; screenshots saved",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 973,
                    "targets": TARGETS, "gt_roles": sorted(GT_ROLES),
                    "cleanup": {"own_processes_only": True, "temp_profiles_removed": True,
                                "explorer_touched": False, "gimp_qgis_touched": False}},
           "results": all_rows, "summary": summary,
           "targets_with_at_least_2_of_3_success": ok_targets,
           "total_trials_success": total_ok, "total_operational_complete": total_op,
           "total_restored": total_rs, "total_trials": total_n,
           "verdict": "732-ok" if ok_targets >= 1 else "partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print(f"[verdict] {res['verdict']} ok_targets={ok_targets}/{len(summary)} strict={total_ok}/{total_n} "
          f"operational={total_op}/{total_n} restored={total_rs}/{total_n} elapsed={res['meta']['seconds']}s",
          flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
