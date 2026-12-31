# M803 Results — NPP Replace All pure SendInput Unicode keyboard input (NO clipboard use at all) + screenshot-only localization + disk semantic verifier sole post-input verifier (guarded live)

- Date: 2026-12-31
- Verdict: **`803-ok`** (all 22 prereg criteria true; per `results/paper/M802_PREREG.md`).
- Live session: 1 (start ~19:34:42 local; elapsed 77.3s; last_run 2026-12-31T19:10:55 → gap 23m47s ≥ 20min; 0 training / 0 collection).
- Evidence: `results/computer_use/m803_npp_replaceall_sendinput_unicode_guarded.json`; script `experiments/computer_use/m803_npp_replaceall_sendinput_unicode_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m803_scratch/`.
- Prereg: `results/paper/M802_PREREG.md`.

## Setup and safety
- Model: single frozen M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 0 training).
- App/session: own Notepad++ `-multiInst -nosession` + own scratch ASCII `m803_live_doc.txt` (3 lines CRLF `M770_OLD alpha` / `M770_OLD beta` / `keep M770 tail`; 2× `M770_OLD`; len 47; original sha256 `7f39230c...`; recreated per trial/deleted; failure restore path available/not needed). Desktop probe `[2560, 1440]` OK; no existing user Notepad++ process; launched pids `[26764, 31680, 13972]`; no visible NPP; no non-own new windows; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp files removed.
- **No clipboard use at all**: zero clipboard API calls, zero Ctrl+C/Ctrl+V, zero clipboard reads/writes/logging (`clipboard_touched=false`, `clipboard_paste_count=0`, `clipboard_copy_count=0`, `clipboard_api_calls=0`, `clipboard_content_never_logged=true`, `inputs_clipboard_untouched=true`).
- **No UIA Edit/ValuePattern/UIA control addressing** (`uia_input_calls=0`, `uia_control_addressing_calls=0`); **no Ctrl+C readback gate**; disk semantic verifier is the sole post-input verifier.
- **New input injection mechanism (route change vs M801)**: `keyboard:sendinput_unicode` via ctypes `user32.SendInput`; per char `INPUT` type=1, `KEYBDINPUT` `wVk=0`, `wScan=ord(ch)`, `dwFlags=KEYEVENTF_UNICODE` 0x0004 keydown + `KEYEVENTF_UNICODE|KEYEVENTF_KEYUP` 0x0006 keyup; sleep 0.05s between chars; bypasses keyboard layout/Shift/IME; all trials same method.

## Protocol executed
Per prereg §2: own NPP/doc → maximize/foreground → `Ctrl+H` #32770 → stability gate → screenshot-only sliding raw_max 512×288 stride 128×96 cell 4px mask `[2,0,2558,1390]` predict `Find what:`/`Replace with:`/`Replace All` → click predicted Find field center → 0.3s → Ctrl+A → 0.12s → SendInput Unicode `M770_OLD` (8 chars) → 0.3s → Replace field same `M770_NEW` → click predicted Replace All → 1.0s → own msgbox safe Enter/WM_CLOSE (detected=false normal) → close dialog (`dialog_closed=true`) → main foreground → `Ctrl+S` (`save_ok=true`) → 0.7s → disk verify forward exact expected_forward; then reverse Ctrl+H Find=`M770_NEW`/Replace=`M770_OLD` → Replace All → Ctrl+S → disk verify exact original → own kill_tree → after-kill exact original → temp delete.

## Results (3 trials, all full success)
- Per trial: 33 steps; 25.01s / 24.21s / 24.70s; **forward_ok 3/3; reverse_ok 3/3; after_kill_ok 3/3; trial_full_success 3/3**; closed loop success 3/3.
- Forward disk exact expected_forward 3/3: `new_count=2`, `old_count=0`, bytes_len 47, sha256 `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`.
- Reverse disk exact original 3/3 (byte-equal): `old_count=2`, `new_count=0`, bytes_len 47, sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`.
- After-kill disk exact original 3/3.
- Predictions: forward 9/9 in_gt/in_client (Find what: [1102,614] logit 0.1606 rank1 margin0; Replace with: [1102,642] logit 0.042 rank1 margin0; Replace All: [1494,674] in GT [1419,660,137,23] logit 2.9886 rank1 margin0); reverse 9/9 in_gt/in_client (Find what: [1158,614] logit 0.1606 rank1 margin0; Replace with: [1162,642] logit 0.042 rank1 margin0; Replace All: [1494,674] logit 2.9886 rank1 margin0); total 18/18 in_gt/in_client; Replace All 6/6 in_gt; infer 0.46–0.82s report only.
- Inputs: all 12 executed fields `input_method="keyboard:sendinput_unicode"`, `typed_len=8`, `sendinput_chars_sent=8`, `sendinput_units=16`, `clipboard_used=false`, `clipboard_paste_used=false`, `uia_used=false`; 0 clipboard API calls; `uia_input_calls=0`.
- Total elapsed 77.3s; 1 live session; 0 training / 0 collection.
- **Postprocess note (honest)**: script derived verdict label copied from M801 still said `"801-ok"` in result assembly (label bug); fixed script label to `803-ok` and recomputed derived top-level verdict from stored criteria (22/22 true → `803-ok`); **raw trial metrics/predictions/disk hashes/inputs unchanged**; `meta.postprocess_note` records this.

## Honest boundaries
- NPP remains the in-domain 7th open-source app targeted route, not held-out generalization; only Replace All task (forward/reverse phases), not all NPP controls/general GUI; offline weak spots Tools 52.5% / Find Next 0/4 / Close 0/4 remain.
- Input is synthetic Unicode keyboard events via Windows SendInput (not physical keyboard, not pixel typing, not OS-level pure screenshot end-to-end); no pre-click field content readback (disk semantic verifier is sole post-input verifier); clipboard completely untouched (0 APIs); no UIA input/control addressing.
- What this adds: NPP Replace All reversible disk closed loop now demonstrated with pure SendInput Unicode input + zero clipboard + screenshot-only localization + disk semantic verifier (3/3 trials full success; 12/12 fields); prior M796 clipboard-paste result and M793 5-step menu+ReplaceAll chain preserved; M801 failure documented as legacy pyautogui keybd_event route blocker.
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 all <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/v3.4/v3.5/v3.6/v3.7; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=4, train_minutes_today=11.17 (cap 600), collect_sessions_today=4, live_sessions_today=15 (M803 adds 1 live).

## Next move
- M804 docs/offline §9.1 next-lever evaluation/prereg (0 train/0 collect/0 live/desktop untouched): e.g., capstone v3.8 addendum consolidation optional, then advance goal-level dimension beyond single NPP Replace All task: NPP new task/feedback (e.g., 5-step menu + ReplaceAll closed loop with zero clipboard? menu keyboard navigation? other controls weak offline?) or new open-source app feasibility per M775 read-only risk review (Firefox closed, GIMP/QGIS untouched) or generalization measurement/cost; select one feasible/safe lever with moves/expected_delta/stop_rule/criteria; preserve all boundaries.
