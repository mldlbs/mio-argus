"""M250: fresh-process Notepad 3-menu sequential open/Esc/UIA-restore pilot.

Prereg: results/paper/M250_PREREG.md
2 fresh Notepad processes x 3 menus (文件->编辑->查看): UIA-only selection -> click ->
verify menu open (MenuItem increase or pixel diff) -> Esc (max 2) until UIA MenuItem count
returns baseline 4 -> next menu; terminate only launched pid after sequence; cleanup required.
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

import numpy as np  # noqa: E402
import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m248_notepad_fresh_process as M248  # noqa: E402

OUT = ROOT / "results/computer_use/m250_notepad_menu_sequence.json"
MENUS = ["文件", "编辑", "查看"]
N_SEQ = 2
PIX_CHANGE = 0.05


def main():
    t_all = time.time()
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)

    seqs = []
    aborted = False
    for si in range(N_SEQ):
        t_seq = time.time()
        before = M247.notepad_pids()
        p = subprocess.Popen(["notepad.exe"])
        win, new_pids, title, cls = M247.find_notepad_window(before, timeout=20)
        if win is None:
            seqs.append({"seq": si + 1, "status": "launch_failed", "new_pids": sorted(new_pids),
                         "cleanup_ok": False, "steps": []})
            print(f"[seq {si+1}] launch failed", flush=True)
            M248.terminate_only_new(before)
            M248.cleanup_check(before)
            aborted = True
            break
        try:
            win.set_focus()
        except Exception:
            pass
        time.sleep(0.8)
        steps = []
        for menu in MENUS:
            base_cands, base_n_menu, base_obs_ms = M247.capture_uia(win)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            base_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
            res = M247.score_click(model, mu, sd, idf, base_cands, menu)
            pd_after = None
            n_after = None
            uia_added = None
            menu_open = False
            obs_after_ms = None
            if res["clicked"]:
                time.sleep(0.8)
                after_cands, n_after, obs_after_ms = M247.capture_uia(win)
                after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after_cands}
                uia_added = len(after_keys - base_keys)
                after_shot = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
                pd_after = M247.pixdiff(after_shot, base_shot)
                menu_open = bool(pd_after > PIX_CHANGE or (n_after or 0) > base_n_menu)
            # Esc close (max 2 attempts) and check UIA MenuItem count back to baseline
            attempts = 0
            n_rest = None
            for _ in range(2):
                pyautogui.press("esc")
                attempts += 1
                time.sleep(0.4)
                _rest_cands, n_rest, _ = M247.capture_uia(win)
                if n_rest == base_n_menu:
                    break
            uia_restored = bool(n_rest == base_n_menu)
            step_ok = bool(res["selected_correct"] and res["safe"] and res["clicked"] and menu_open and uia_restored)
            step = {
                "step": len(steps) + 1, "menu": menu,
                "base_n_cands": len(base_cands), "base_n_menuitem": base_n_menu,
                "base_obs_ms": round(base_obs_ms, 2),
                "after_obs_ms": round(obs_after_ms, 2) if obs_after_ms is not None else None,
                "n_menu_after": n_after, "uia_key_added": uia_added,
                "first": res, "pixel_diff_after": None if pd_after is None else round(pd_after, 4),
                "menu_open_verified": menu_open,
                "esc_attempts": attempts, "n_menu_restore": n_rest,
                "uia_restored": uia_restored, "step_ok": step_ok,
            }
            steps.append(step)
            print(f"[seq{si+1} {menu}] top={res['model_top1_text']!r} cls={res['top_class']}/{res['top_control_type']} "
                  f"rect={res['model_top1_rect']} sel={res['selected_correct']} clicked={res['clicked']} "
                  f"pd_after={step['pixel_diff_after']} nmenu {base_n_menu}->{n_after}->{n_rest} "
                  f"esc={attempts} open={menu_open} restored={uia_restored} OK={step_ok}", flush=True)
        killed = M248.terminate_only_new(before)
        cleanup_ok, remaining = M248.cleanup_check(before)
        seq_ok = bool(len(steps) == len(MENUS) and all(s["step_ok"] for s in steps) and cleanup_ok)
        row = {
            "seq": si + 1, "notepad_title": title, "notepad_class": cls,
            "new_pids": sorted(new_pids), "killed_pids": killed, "remaining_pids": remaining,
            "cleanup_ok": cleanup_ok, "steps": steps, "seq_full_success": seq_ok,
            "seq_seconds": round(time.time() - t_seq, 2),
        }
        seqs.append(row)
        print(f"[seq {si+1}/2] cleanup={cleanup_ok} remaining={remaining} SEQ_OK={seq_ok}", flush=True)
        if not cleanup_ok:
            print("[abort] cleanup failed for launched notepad", flush=True)
            aborted = True
            break

    n_steps = sum(len(s.get("steps", [])) for s in seqs)
    succ_steps = sum(1 for s in seqs for st in s.get("steps", []) if st.get("step_ok"))
    clean_seqs = sum(1 for s in seqs if s.get("cleanup_ok"))
    full_seqs = sum(1 for s in seqs if s.get("seq_full_success"))
    if clean_seqs != N_SEQ or succ_steps <= 3:
        verdict = "fail"
    elif succ_steps >= 5:
        verdict = "strong"
    elif succ_steps == 4:
        verdict = "partial"
    else:
        verdict = "fail"
    res = {
        "status": "ok" if not aborted else "aborted",
        "meta": {
            "menus": MENUS, "n_sequences": N_SEQ, "n_steps": n_steps,
            "pixel_change_threshold": PIX_CHANGE, "model_params": 7745,
            "seconds": round(time.time() - t_all, 1),
            "note": "2 fresh Notepad processes x3 menus sequential open/Esc/UIA-restore; UIA-only candidate pool; "
                    "only launched new pids terminated; cleanup 2/2 required; no input/no save",
        },
        "summary": {
            "n_sequences": N_SEQ, "cleanup_ok_sequences": clean_seqs,
            "n_menu_steps": n_steps, "menu_steps_success": succ_steps,
            "full_sequences_success": full_seqs, "verdict": verdict,
            "strong_ge_5_of_6": bool(succ_steps >= 5 and clean_seqs == N_SEQ),
            "partial_4_of_6": bool(succ_steps == 4 and clean_seqs == N_SEQ),
            "fail_le_3_of_6": bool(succ_steps <= 3 or clean_seqs != N_SEQ),
        },
        "sequences": seqs,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(res["summary"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
