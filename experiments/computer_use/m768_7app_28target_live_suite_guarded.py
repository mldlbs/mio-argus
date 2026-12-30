"""M768: 7-app 28-target guarded live merge (old 6-app M758 route + NPP M767 branch).

Prereg: results/paper/M768_PREREG.md
- Hard gate satisfied: M767 767-ok committed.
- Old 6-app 23-target branch: reuse M758 script protocol unchanged (7 frozen
  checkpoints union 1,381,520 params; 打印 -> M756 new_alone 197,360;
  打开/媒体(M) Alt+M -> M687+M698 394,720; other 20 -> 6 frozen-model mean
  1,184,160; old vocab80; expected OS print dialogs classification/close/restore).
- NPP 5-target branch: reuse M767 script protocol unchanged (single M765 recipe
  v2 checkpoint V_task=12 188,588 params; 5 reversible menus File/Edit/Search/
  View/Settings x3=15 trials; own NPP/temp doc; screenshot-only sliding mask
  [2,0,2558,1390]; M752 robustness/Esc/restore pd_restore<0.05).
- Combined params 1,570,108 <=1e8; 0 training/0 collection; 28 targets x3 = 84
  trials; separate branch inference/guard/restore; own process/temp cleanup;
  non-own new windows strict guard0.

Usage:
  python -u experiments/computer_use/m768_7app_28target_live_suite_guarded.py --dry-run
  python -u experiments/computer_use/m768_7app_28target_live_suite_guarded.py
Output: results/computer_use/m768_7app_28target_live_suite_guarded.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m768_scratch/
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import torch  # noqa: E402

import m758_new_sumatra_live_suite_v2_guarded as M758  # noqa: E402
import m764_npp_capture_round2 as CAP  # noqa: E402
import m767_npp_live_suite_guarded as M767  # noqa: E402

OUT = ROOT / "results/computer_use/m768_7app_28target_live_suite_guarded.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m768_scratch"
OLD_OUT = SCRATCH / "m758_old_branch.json"
OLD_SCRATCH = SCRATCH / "m758_old"
NPP_OUT = SCRATCH / "m767_npp_branch.json"
NPP_SCRATCH = SCRATCH / "m767_npp"
STATE_PATH = ROOT / "results/paper/AUTONOMY_STATE.json"
M768_PREREG = ROOT / "results/paper/M768_PREREG.md"
W0, H0 = 2560, 1440
APP_PROC_KEYS = ("notepad++", "vlc", "soffice", "libreoffice", "sumatrapdf")


def load_state():
    try:
        s = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        return s.get("version"), s.get("budget", {})
    except Exception:
        return None, {}


def app_processes():
    out = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            n = (p.info.get("name") or "").lower()
            if any(k in n for k in APP_PROC_KEYS):
                out.append({"pid": p.info.get("pid"), "name": p.info.get("name")})
        except Exception:
            pass
    return out


def validate_dry():
    # old branch: 7 frozen checkpoints same vocab80, union 1,381,520 <=1e8
    ck0 = torch.load(str(M758.CKPT), map_location="cpu", weights_only=False)
    vocab = list(ck0["vocab"])
    vmap = {w: i for i, w in enumerate(vocab)}
    assert len(vocab) == 80, len(vocab)
    logs = []
    params_old = 0
    for cp in M758.CKPTS + [M758.CKPT_NEW]:
        ck_i = torch.load(str(cp), map_location="cpu", weights_only=False)
        assert list(ck_i["vocab"]) == vocab, cp.name
        mi = M758.M687.GuiGroundV5(len(vocab))
        mi.load_state_dict(ck_i["state_dict"])
        n = sum(p.numel() for p in mi.parameters())
        assert n == 197360, (cp.name, n)
        params_old += n
        logs.append({"path": str(cp.relative_to(ROOT)).replace("\\", "/"), "params": n,
                     "arch_ckpt": ck_i.get("arch"), "arch_loaded": "GuiGroundV5"})
    assert len(logs) == 7 and params_old == 1381520, (len(logs), params_old)
    old_targets = []
    for app, targets in M758.APP_TARGETS:
        for tg in targets:
            assert tg in vmap, (app, tg)
            old_targets.append(f"{app}:{tg}")
    assert len(old_targets) == 23, len(old_targets)
    # npp branch: single recipe v2 checkpoint
    npp_model, npp_vocab, npp_vmap, npp_ck = M767.load_model()
    npp_params = sum(p.numel() for p in npp_model.parameters())
    assert npp_params == 188588, npp_params
    assert npp_vocab == M767.V_TASK, npp_vocab
    for tg in M767.TARGETS:
        assert tg in npp_vmap, tg
    combined = params_old + npp_params
    assert combined == 1570108 <= 10 ** 8, combined
    out = {
        "mode": "dry-run", "training_performed": False, "collection_performed": False,
        "live_performed": False, "desktop_untouched": True, "output_written": False,
        "m768_prereg_exists": M768_PREREG.exists(),
        "old_6app": {
            "models": logs, "params": params_old, "vocab_size": len(vocab),
            "targets_count": len(old_targets), "targets": old_targets,
            "trials": len(old_targets) * 3,
            "routing": "打印 -> M756 new_alone 197,360; 打开/媒体(M) Alt+M -> M687+M698 394,720; other 20 -> 6 frozen-model mean 1,184,160",
        },
        "npp": {
            "checkpoint": str(M767.CKPT.relative_to(ROOT)).replace("\\", "/"),
            "params": npp_params, "vocab_size": len(npp_vocab), "split": npp_ck.get("split"),
            "targets": M767.TARGETS, "trials": len(M767.TARGETS) * M767.TRIALS_PER_TARGET,
            "gt_rects": M767.GT_RECTS, "mask_rect": M767.NPP_MASK_RECT,
        },
        "combined_params": combined, "combined_targets": 28, "combined_trials": 84,
        "estimate_live_seconds": "~30-40min (old 69 trials ~25min + NPP 15 trials ~2-3min)",
        "note": "M768 dry-run only: branches/checkpoints/vocab/targets/params validated; no desktop/live/output",
    }
    print(json.dumps(out, ensure_ascii=False, indent=1), flush=True)


def write_abort(status, note, t_all, extra=None):
    state_v, budget = load_state()
    res = {
        "status": status, "verdict": "partial",
        "meta": {
            "note": note, "seconds": round(time.time() - t_all, 1),
            "state_version_before": state_v, "budget_before": budget,
            "no_training": True, "no_collection": True, "no_live": True,
            "desktop_untouched": True,
        },
        "results": [], "summary": {}, "errors": [],
        "branches": {},
    }
    if extra:
        res.update(extra)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[abort] {status} {note} -> {OUT}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        validate_dry()
        return

    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    OLD_SCRATCH.mkdir(parents=True, exist_ok=True)
    NPP_SCRATCH.mkdir(parents=True, exist_ok=True)
    state_v, budget = load_state()
    assert M768_PREREG.exists(), "M768_PREREG missing"
    # desktop probe
    try:
        probe = pyautogui.screenshot()
        probe_size = list(probe.size)
    except Exception as e:
        write_abort("desktop_unavailable", f"desktop screenshot failed: {e!r}", t_all)
        return
    if tuple(probe_size) != (W0, H0):
        write_abort("desktop_unexpected_size", f"desktop size {probe_size} != {(W0, H0)}", t_all,
                    {"meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": True, "desktop_untouched": True,
                              "note": "M768 abort: unexpected desktop size"}})
        return
    before_procs = app_processes()
    if before_procs:
        write_abort("existing_app_process", "existing user app process present; never touch user process", t_all,
                    {"existing": before_procs, "meta": {"desktop_probe_size": probe_size,
                                                         "state_version_before": state_v,
                                                         "budget_before": budget,
                                                         "no_training": True, "no_collection": True,
                                                         "no_live": True, "desktop_untouched": True,
                                                         "note": "M768 abort: existing user app process"}})
        return
    before_wins = CAP.visible_windows()

    # ---- Branch 1: old 6-app 23-target M758 protocol unchanged ----
    print("[branch 1/2] old 6-app 23-target M758 route (69 trials) ...", flush=True)
    M758.OUT = OLD_OUT
    M758.SCRATCH = OLD_SCRATCH
    old_err = None
    try:
        M758.main()
    except Exception as e:
        old_err = repr(e)
        print(f"[branch 1/2] ERROR {old_err}", flush=True)
    old_res = None
    if OLD_OUT.exists():
        try:
            old_res = json.loads(OLD_OUT.read_text(encoding="utf-8"))
        except Exception as e:
            old_err = old_err or repr(e)
    if old_res is None:
        write_abort("old_branch_failed", f"old 6-app branch failed: {old_err}", t_all,
                    {"meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": False, "desktop_untouched": False,
                              "old_branch_error": old_err, "note": "M768 abort: old branch failed"}})
        return
    if old_res.get("status") != "ok":
        write_abort("old_branch_" + str(old_res.get("status")),
                    f"old 6-app branch aborted: {old_res.get('status')}", t_all,
                    {"branches": {"old_6app": old_res},
                     "meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": True, "desktop_untouched": True,
                              "note": "M768 abort: old branch status not ok"}})
        return

    # ---- Branch 2: NPP 5-target M767 protocol unchanged ----
    print("[branch 2/2] NPP 5-target M767 branch (15 trials) ...", flush=True)
    M767.OUT = NPP_OUT
    M767.SCRATCH = NPP_SCRATCH
    npp_err = None
    try:
        M767.main()
    except Exception as e:
        npp_err = repr(e)
        print(f"[branch 2/2] ERROR {npp_err}", flush=True)
    npp_res = None
    if NPP_OUT.exists():
        try:
            npp_res = json.loads(NPP_OUT.read_text(encoding="utf-8"))
        except Exception as e:
            npp_err = npp_err or repr(e)
    if npp_res is None:
        write_abort("npp_branch_failed", f"NPP branch failed: {npp_err}", t_all,
                    {"branches": {"old_6app": old_res},
                     "meta": {"desktop_probe_size": probe_size, "state_version_before": state_v,
                              "budget_before": budget, "no_training": True, "no_collection": True,
                              "no_live": False, "desktop_untouched": False,
                              "npp_branch_error": npp_err, "note": "M768 abort: NPP branch failed"}})
        return

    # ---- wrapper-level cleanup/guard snapshot ----
    time.sleep(0.5)
    after_procs = app_processes()
    before_pids = {p["pid"] for p in before_procs}
    leftover_app_procs = [p for p in after_procs if p["pid"] not in before_pids]
    after_wins = CAP.visible_windows()
    wrapper_nonown_new = []
    for hh, info in after_wins.items():
        if hh in before_wins:
            continue
        title_class = ((info.get("title") or "") + " " + (info.get("class") or "")).lower()
        if any(k in title_class for k in ("notepad", "vlc", "libreoffice", "soffice", "sumatra")):
            continue
        wrapper_nonown_new.append({"hwnd": hh, **info})
    wrapper_cleanup_ok = bool(len(leftover_app_procs) == 0)
    wrapper_nonown_total = len(wrapper_nonown_new)

    # ---- combine ----
    old_rows = []
    old_summary = old_res.get("summary", {})
    old_results = old_res.get("results", {})
    for key, rows in old_results.items():
        for r in rows:
            rr = dict(r)
            rr["branch"] = "old_6app"
            rr["key"] = key
            rr["strict"] = bool(r.get("success"))
            rr["pred_in_gt"] = bool(r.get("pred_in_gt_rect"))
            old_rows.append(rr)
    npp_rows = []
    for r in npp_res.get("results", []):
        rr = dict(r)
        rr["branch"] = "notepadpp"
        rr["key"] = "notepadpp:" + str(r.get("target"))
        rr["operational_complete"] = bool(r.get("operational_complete"))
        rr["strict"] = bool(r.get("success"))
        rr["pred_in_gt"] = bool(r.get("in_gt"))
        npp_rows.append(rr)
    combined_rows = old_rows + npp_rows

    # old totals
    old_targets_ge2 = int(old_res.get("targets_with_at_least_2_of_3_success", 0))
    old_strict = int(old_res.get("total_trials_success", 0))
    old_op = int(old_res.get("total_operational_complete", 0))
    old_restored = int(old_res.get("total_restored", 0))
    old_trials = int(old_res.get("total_trials", len(old_rows)))
    old_pic = sum(1 for r in old_rows if r.get("pred_in_client"))
    old_pig = sum(1 for r in old_rows if r.get("pred_in_gt"))
    old_guard = int(old_res.get("guard_violations", 0))
    old_nonown = int(old_res.get("nonown_new_windows_total", 0))
    old_errors = [{"key": r.get("key"), "trial": r.get("trial"), "error": r.get("error")}
                  for r in old_rows if r.get("error")]
    old_expected_total = int(old_res.get("expected_print_dialogs_total", 0))
    old_expected_unclosed = sum(int(r.get("expected_print_dialogs_visible_after", 0) or 0) for r in old_rows)
    old_meta_cleanup = old_res.get("meta", {}).get("cleanup", {})
    old_cleanup_ok = bool(old_res.get("status") == "ok")

    # npp totals
    npp_targets_ge2 = int(npp_res.get("targets_with_at_least_2_of_3_success", 0))
    npp_strict = int(npp_res.get("total_strict_success", 0))
    npp_op = int(npp_res.get("total_operational_complete", 0))
    npp_restored = int(npp_res.get("total_restored", 0))
    npp_trials = int(npp_res.get("total_trials", len(npp_rows)))
    npp_pic = int(npp_res.get("total_pred_in_client", sum(1 for r in npp_rows if r.get("pred_in_client"))))
    npp_pig = int(npp_res.get("total_pred_in_gt", sum(1 for r in npp_rows if r.get("pred_in_gt"))))
    npp_guard = int(npp_res.get("guard_violations", 0))
    npp_nonown = int(npp_res.get("nonown_new_windows_total", 0))
    npp_errors = list(npp_res.get("errors", []))
    npp_cleanup_ok = bool(npp_res.get("meta", {}).get("cleanup", {}).get("cleanup_ok", False))

    # combined summary map: old keys + notepadpp:<target>
    summary = dict(old_summary)
    for tg, s in npp_res.get("summary", {}).items():
        summary[f"notepadpp:{tg}"] = s

    total_targets = len(old_summary) + len(npp_res.get("summary", {}))
    targets_ge2 = old_targets_ge2 + npp_targets_ge2
    total_strict = old_strict + npp_strict
    total_op = old_op + npp_op
    total_restored = old_restored + npp_restored
    total_trials = old_trials + npp_trials
    total_pic = old_pic + npp_pic
    total_pig = old_pig + npp_pig
    guard_total = old_guard + npp_guard + (1 if wrapper_nonown_total > 0 else 0)
    nonown_total = old_nonown + npp_nonown + wrapper_nonown_total
    all_errors = ([{"branch": "old_6app", **e} for e in old_errors] +
                  [{"branch": "notepadpp", **e} for e in npp_errors])
    if old_err:
        all_errors.append({"branch": "old_6app", "error": old_err})
    if npp_err:
        all_errors.append({"branch": "notepadpp", "error": npp_err})
    cleanup_ok = bool(old_cleanup_ok and npp_cleanup_ok and wrapper_cleanup_ok)

    criteria = {
        "gate_m767_767_ok": True,
        "m768_prereg_exists": True,
        "one_live_session": True,
        "no_training_no_collection": True,
        "trials_completed_84": bool(total_trials == 84),
        "total_targets_ge_27_of_28": bool(targets_ge2 >= 27),
        "strict_total_ge_82_of_84": bool(total_strict >= 82),
        "restored_total_ge_82_of_84": bool(total_restored >= 82),
        "pred_in_client_eq_84": bool(total_pic == 84),
        "npp_branch_no_regression": bool(npp_targets_ge2 >= 4 and npp_strict >= 13 and npp_restored >= 14),
        "old_6app_branch_maintained": bool(old_targets_ge2 >= 22 and old_strict >= 67 and old_restored >= 68),
        "expected_print_dialogs_no_visible_residual": bool(old_expected_unclosed == 0),
        "guard_violations_zero": bool(guard_total == 0),
        "nonown_new_windows_zero": bool(nonown_total == 0),
        "cleanup_ok": bool(cleanup_ok),
        "errors_empty": bool(len(all_errors) == 0),
    }
    verdict = "768-ok" if all(criteria.values()) else "partial"
    combined_meta = {
        "note": (
            "M768 7-app 28-target guarded live merge (0 training/0 collection; 1 live session): "
            "old 6-app 23-target M758 route unchanged (7 frozen checkpoints union 1,381,520 params; "
            "打印->M756 new_alone 197,360; 打开/媒体(M) Alt+M->M687+M698 394,720; other 20->6 "
            "frozen-model mean 1,184,160; old vocab80; expected OS print dialog classification/close/"
            "restore; M752 robustness) + NPP 5-target M767 branch unchanged (single M765 recipe v2 "
            "checkpoint V_task=12 188,588 params; File/Edit/Search/View/Settings x3=15 trials; own "
            "NPP -multiInst -nosession + own temp doc; screenshot-only sliding mask [2,0,2558,1390]; "
            "M752 robustness/Esc/restore pd_restore<0.05); combined params 1,570,108 <=1e8; 28 "
            "targets x3=84 trials; separate branches inference/guard/restore; own process/temp "
            "cleanup; non-own strict guard0."
        ),
        "seconds": round(time.time() - t_all, 1),
        "state_version_before": state_v,
        "budget_before": budget,
        "desktop_probe_size": probe_size,
        "no_training": True, "no_collection": True,
        "live_sessions": 1,
        "combined_params": 1570108,
        "old_6app_params": 1381520,
        "npp_params": 188588,
        "targets_total": total_targets,
        "trials_total": total_trials,
        "old_6app_targets": len(old_summary),
        "npp_targets": len(npp_res.get("summary", {})),
        "old_6app_trials": old_trials,
        "npp_trials": npp_trials,
        "expected_print_dialogs_total": old_expected_total,
        "expected_print_dialogs_visible_after": old_expected_unclosed,
        "expected_print_dialogs_note": "expected OS print dialogs recorded/closed; visible_after must be 0; not guard/nonown_other",
        "wrapper_cleanup": {
            "leftover_app_processes": leftover_app_procs,
            "nonown_new_windows_after_both": wrapper_nonown_new,
            "wrapper_cleanup_ok": wrapper_cleanup_ok,
        },
        "branches": {
            "old_6app": {"out": str(OLD_OUT.relative_to(ROOT)).replace("\\", "/"),
                         "meta": old_res.get("meta", {}), "summary": old_summary},
            "npp": {"out": str(NPP_OUT.relative_to(ROOT)).replace("\\", "/"),
                    "meta": npp_res.get("meta", {}), "summary": npp_res.get("summary", {})},
        },
        "criteria": criteria,
    }
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": combined_meta,
        "summary": summary,
        "results": combined_rows,
        "branches": {"old_6app": old_res, "npp": npp_res},
        "errors": all_errors,
        "total_trials": total_trials,
        "total_strict_success": total_strict,
        "total_operational_complete": total_op,
        "total_restored": total_restored,
        "total_pred_in_client": total_pic,
        "total_pred_in_gt": total_pig,
        "targets_with_at_least_2_of_3_success": targets_ge2,
        "guard_violations": guard_total,
        "nonown_new_windows_total": nonown_total,
        "expected_print_dialogs_total": old_expected_total,
        "expected_print_dialogs_visible_after": old_expected_unclosed,
        "verdict": verdict,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} targets_ge2={targets_ge2}/{total_targets} strict={total_strict}/{total_trials} "
          f"op={total_op}/{total_trials} restored={total_restored}/{total_trials} "
          f"pred_in_client={total_pic}/{total_trials} guard={guard_total} nonown={nonown_total} "
          f"print_dialogs={old_expected_total} visible_after={old_expected_unclosed} "
          f"cleanup_ok={cleanup_ok} errors={len(all_errors)} elapsed={round(time.time()-t_all,1)}s", flush=True)
    print(f"[branches] old targets_ge2={old_targets_ge2}/23 strict={old_strict}/69 restored={old_restored}/69; "
          f"npp targets_ge2={npp_targets_ge2}/5 strict={npp_strict}/15 restored={npp_restored}/15", flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
