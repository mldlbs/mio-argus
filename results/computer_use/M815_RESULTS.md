# M815 Results (attempt1 partial) — restricted live using M811 partial checkpoint with empty-dialog pre-prediction of 5 controls (6-step menu + Find Next + ReplaceAll + Close; guarded live)

- Date: 2027-01-01
- Verdict: **attempt1 `partial` (not `815-ok`)** due to script alive-check bug; **attempt2 rerun planned under same `M814_PREREG` with fixed script** (M796 attempt1/attempt2 precedent).
- Live session: 1 (start ~01:10:08 local; elapsed 132.8s; last_run 2027-01-01T00:40:52 → gap ~29m16s ≥20min; 0 training / 0 collection; new day 2027-01-01 live count 1→2).
- Evidence retained: `results/computer_use/m815_npp_6step_empty_dialog_pred_findnext_replaceall_close_guarded_attempt1_partial.json`; script `experiments/computer_use/m815_npp_6step_empty_dialog_pred_findnext_replaceall_close_guarded.py` (alive-check fixed after attempt1); screens `artifacts/computer_use/m5v/noncanvas_m672/m815_scratch/`.
- Prereg: `results/paper/M814_PREREG.md`.

## Setup and safety
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run + live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Own NPP `-multiInst -nosession` + own scratch ASCII `m815_live_doc.txt`; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[28452, 38196, 42624]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate; input `keyboard:sendinput_unicode`.

## Protocol executed
- Part 1: 6-step menu `File→Edit→Search→View→Settings→Tools` (screenshot-only) → **18/18 strict/restored/pred_in_client/menu_opened**.
- Part 2: `Ctrl+H` #32770 → stability gate → screenshot empty dialog → predict 5 controls (**Find what: [1102,614] in_gt; Replace with: [1102,642] in_gt; Replace All [1490,674] in_gt; Find Next [1490,614] in_gt/in_client rank1 logit 4.4913; Close [1486,742] in_gt/in_client rank1 logit 5.8576** — all 5 passed on empty dialog, confirming the M813 distribution-shift fix) → fill fields via SendInput Unicode (6/6 fields ok) → click stored Find Next [1490,614] → 0.5s → dialog visible true, but `CAP.own_extra_windows(pid,h)` returned 1 which is the open Replace dialog `dh` itself (the helper lists all visible own windows besides main h, including the dialog). Script's check `len(extra_fn)==0` wrongly marked `dialog_alive_after_find_next=false` → `find_next_dialog_not_alive_after_click` early return → safe helper closed dialog; **Replace All / Close were never clicked**.
- Per trial: 64 steps; 43.61s / 42.90s / 42.96s; total 132.8s; forward 0/3; reverse skipped 3/3; after-kill exact original 3/3; combined chain 0/3.
- Menu preds: File [18,34], Edit [50,34], Search [94,34], View [142,34], Settings [330,34], Tools [386,34]; pd_restore 0.00206–0.00545.

## Failure analysis / script fix (honest)
- **Component fix verified**: predicting all 5 controls on the empty-field dialog screenshot before typing worked for both new controls: Find Next [1490,614] in_gt/in_client rank1 logit 4.4913 (vs M813 typed-field miss [1126,646]); Close [1486,742] in_gt/in_client rank1 logit 5.8576. The M813 distribution-shift hypothesis is supported.
- **Attempt1 failure is an implementation bug**, not model failure: `CAP.own_extra_windows(pid,h)` includes the open Replace dialog itself; alive check must exclude `dh`. Script fixed: `extra_fn = [oh for oh in extra_fn_all if oh != dh]`; records both `own_extra_windows_after_find_next` (excluding dialog) and `own_extra_windows_including_dialog_after_find_next`. No task/GT/model/prereg criteria changed. Attempt1 JSON retained with `meta.postprocess_note`; raw evidence unchanged; no ReplaceAll/Close/disk success claim from attempt1.
- Attempt2 will rerun under same `M814_PREREG` with fixed script; attempt1 counted as 1 live session (today live 2).

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; only specified 6-step menu+FindNext+ReplaceAll+Close task; M811/M807 checkpoints remain partial (not retroactively ok); old M765 canonical untouched; Find Next semantic verification not achieved in attempt1 (not usable because ReplaceAll/Close never ran; dialog-alive false was bug); synthetic Unicode keyboard events not pixel typing; no pre-click field readback (disk semantic verifier sole post-input verifier); clipboard untouched (0 APIs); no UIA; Firefox route closed negative assets; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=2 (M813 + M815 attempt1).

## Next move
- M816 M815 attempt2 live with fixed script under `M814_PREREG` (after ≥20min anti-jitter; 1 live; 0 train/0 collect): py_compile/--dry-run then same protocol; canonical JSON `m815_npp_6step_empty_dialog_pred_findnext_replaceall_close_guarded.json`; count live 2→3. If attempt2 `815-ok`, update reports/state/capstone v3.9 optional; if partial, record blocker/section 5 route change (candidate b drop Find Next or capstone v3.9).
