# M801 Results — NPP Replace All pure keyboard input (NO clipboard use at all) + screenshot-only localization + disk semantic verifier sole post-input verifier (guarded live)

- Date: 2026-12-31
- Verdict: **partial (`801-partial`)** per `results/paper/M800_PREREG.md` criteria (not `801-ok`).
- Live session: 1 (start ~18:40:27 local; elapsed 54.2s; last_run 2026-12-31T18:11:05 → gap ~29m22s ≥ 20min; 0 training / 0 collection).
- Evidence: `results/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.json`; script `experiments/computer_use/m801_npp_replaceall_keyboard_diskverify_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m801_scratch/`.
- Prereg: `results/paper/M800_PREREG.md`.

## Setup and safety
- Model: single frozen M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 0 training).
- App/session: own Notepad++ `-multiInst -nosession` + own scratch ASCII `m801_live_doc.txt` (3 lines CRLF `M770_OLD alpha` / `M770_OLD beta` / `keep M770 tail`; 2× `M770_OLD`; len 47; original sha256 `7f39230c...`; recreated per trial/deleted). Desktop probe `[2560, 1440]` OK; no existing user Notepad++ process; launched pids `[33412, 38208, 11864]`; no visible NPP; no non-own new windows; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp files removed; reversible restore path available (on failure restore own scratch original bytes from memory before kill; in this run disk was already original after each failed forward so `restored_from_memory_after_failure=false`).
- **No clipboard use at all**: script contains zero clipboard API calls, zero Ctrl+C/Ctrl+V, zero clipboard reads/writes/logging (`clipboard_touched=false`, `clipboard_paste_count=0`, `clipboard_copy_count=0`, `clipboard_api_calls=0`, `clipboard_content_never_logged=true`, `inputs_clipboard_untouched=true`). This is an even cleaner boundary than M796/M799.
- **No Ctrl+C readback gate**, no UIA Edit/ValuePattern/UIA control addressing (`uia_input_calls=0`); disk semantic verifier is the sole post-input verifier.

## Protocol executed
Per prereg §2: own NPP/doc → `Ctrl+H` #32770 → stability gate → screenshot-only sliding raw_max 512×288 stride 128×96 cell 4px mask `[2,0,2558,1390]` predict `Find what:`/`Replace with:`/`Replace All` → click predicted Find field center → 0.3s → Ctrl+A → 0.12s → pure keyboard type `M770_OLD` (strategy A `keyboard:explicit_shift` or B `keyboard:write`) → 0.3s → Replace field same `M770_NEW` → click predicted Replace All → 1.0s → own msgbox safe Enter/WM_CLOSE → close dialog → main foreground → Ctrl+S → 0.7s → disk verify forward exact expected_forward.
- Adaptive strategies per prereg: trial 1 A (`keyboard:explicit_shift`), trial 2 B (`keyboard:write`, since trial 1 forward failed), trial 3 A (no successful strategy yet).

## Results (3 trials)
- Predictions: forward `Find what:` **3/3 in_gt/in_client** (pred [1102,614], logit 0.1606, rank1, margin0, infer 0.57s sample); `Replace with:` **3/3 in_gt/in_client** (pred [1102,642], logit 0.042, rank1, margin0, infer 0.37s sample); `Replace All` **3/3 in_gt/in_client** (pred [1494,674] in GT [1419,660,137,23], logit 2.9886, rank1, margin0, infer 0.36s sample). Total forward predictions 9/9 in_gt/in_client.
- Per trial: 20 steps; 18.10s / 14.70s / 18.07s; `replace_all_clicked=true`; `dialog_closed=true`; `save_ok=true`; msgbox `detected=false` normal; **forward disk verify failed 3/3**: disk unchanged (bytes_len 47, sha `7f39230c...`, old_count 2, new_count 0) → Replace All was a no-op because the Find/Replace fields did not receive the typed text.
- Therefore `forward_ok 0/3`; reverse phases skipped 3/3 (`reverse_skipped=true`, `reverse_preds 0/0`); `after_kill_ok 3/3` (original untouched); `trial_full_success 0/3`; total 54.2s; 1 live session; 0 training / 0 collection.
- Failed criteria: `trials_full_success_ge_2`, `forward_disk_ok_ge_2`, `reverse_disk_ok_ge_2`, `reverse_executed_ge_6_all_in_gt`; all other criteria true (forward controls each 3/3 in_gt, input_method_all_keyboard true, clipboard_touched_false/paste=0/copy=0/content_never_logged true, no UIA calls, cleanup/guard0/nonown0/errors[]).

## Failure analysis and component finding (honest)
- Both pure keyboard strategies (A per-char explicit Shift keyDown/press/keyUp; B `pyautogui.write(interval=0.05)`) failed to put text into the NPP Replace dialog fields: after clicking predicted field centers and Ctrl+A (same click coordinates and wait protocol that worked with clipboard paste in M796), synthetic keyboard input produced no text, Replace All did nothing, disk stayed original.
- This is consistent with M771 partial (pure keyboard `type_ascii` failed forward 0/3) and explains M799 (its readback gate was invalid because dialog Ctrl+C is a no-op, so keyboard typing was never verified); combined pure keyboard route now has 3 unsuccessful attempts (M771, M799 gate-blocked, M801 disk-confirmed no-op with two strategies) → per §5 **pure keyboard pyautogui route in NPP Replace dialog is blocked**; no blind repeat. The no-clipboard safety protocol itself worked cleanly (zero clipboard calls, guard0, cleanup, reversible restore path).
- Working capability remains: M796 (`796-ok`) screenshot-only localization + clipboard paste input + disk semantic closed loop; M793 (`793-ok`) 5-step menu + Replace All chain. M796 readback caveat already recorded (its disk exact 3/3 remains valid evidence paste loop worked).

## Honest boundaries
- NPP remains the in-domain 7th open-source app targeted route, not held-out generalization; only Replace All task (forward/reverse phases), not all NPP controls/general GUI; offline weak spots Tools 52.5% / Find Next 0/4 / Close 0/4 remain.
- M801 is partial: no new capability claim; pure keyboard input and no-clipboard input in NPP Replace dialog are not proven (synthetic keyboard events did not land); keyboard events are not pixel typing; clipboard was completely untouched (no clipboard API calls).
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 all <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/v3.4/v3.5/v3.6/v3.7; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=4, train_minutes_today=11.17 (cap 600), collect_sessions_today=4, live_sessions_today=14 (M801 adds 1 live).

## Next move
- M802 docs/offline component analysis + next route prereg (0 train/0 collect/0 live/desktop untouched): record pure keyboard pyautogui route blocker (M771+M799+M801, 3 attempts); evaluate safe/feasible next goal-level lever per §9.1 — e.g., (a) alternative generic OS input mechanism (Windows SendInput Unicode KEYEVENTF_UNICODE) as a distinct route only if justified vs §5 blocker, or (b) degrade pure keyboard attempt and pivot to a working-capability extension / new goal-level dimension (NPP new task/feedback or new app feasibility per M775) — select one, write `results/paper/M802_PREREG.md` with moves/expected_delta/stop_rule/criteria/safety/fallback, and preserve all boundaries.
