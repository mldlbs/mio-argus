# M826 Results — restricted live using M811 partial checkpoint: 6-step menu incl Tools + new variable-length token pair M826_OLD_TOKEN(14)/M826_NEW(8) reversible ReplaceAll disk loop + predicted Close dialog_closed

- Date: 2027-01-01
- Verdict: **`826-ok`** (all criteria true; 3/3 trials full chain success; forward exact 3/3, reverse exact 3/3; Close 6/6 in_gt/clicked/dialog_closed; 12/12 variable-length SendInput Unicode fields).
- Live session: 1 (run start ~06:39:46; elapsed 173.8s; last_run 2027-01-01T06:10:43 → gap ~29m03s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 7→8).
- Evidence: `results/computer_use/m826_npp_6step_vartoken_replaceall_close_guarded.json`; script `experiments/computer_use/m826_npp_6step_vartoken_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m826_scratch/`; prereg `results/paper/M826_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Route scope (preserved from M822/M824): 6-step menu incl Tools + ReplaceAll disk loop + predicted Close with M809-style timing after Replace All; **NO Find Next predictions/clicks; NO clearing/focus restore**.
- **New variable-length token pair**: `M826_OLD_TOKEN` (14 chars) / `M826_NEW` (8 chars); own scratch ASCII `m826_live_doc.txt` = `M826_OLD_TOKEN alpha\r\nM826_OLD_TOKEN beta\r\nkeep M826 tail\r\n` (2×OLD, len59 sha `d20e88bbd9d999f4346883e49e28aa52d515a48f573e915d3a182fe7e7d3b50d`); expected forward = `M826_NEW alpha\r\nM826_NEW beta\r\nkeep M826 tail\r\n` (2×NEW, len47 sha `75d20ef14e8760c4a387ccb659f6fb4a2899dd3414c857aec675890be96d31e2`).
- Own NPP `-multiInst -nosession` + own scratch ASCII; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[39688, 41164, 29336]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`.

## Results (3 trials, 84 steps each; 57.06 / 56.75 / 56.65s; total 173.8s)
- Part 1: 6-step menu `File→Edit→Search→View→Settings→Tools`: **strict/restored/pred_in_client/menu_opened 18/18**; each menu label 3/3 in_gt; pd_restore 0.00170–0.00521.
- Part 2: 2 phases/trial (`forward → reverse`): **6/6 phases ok**; all **18/18** dialog 3-control predictions in_gt/in_client:
  - Forward (empty dialog, 3/3 identical): Find what [1102,614] rank1 logit -0.1053; Replace with [1102,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse (reopened pre-filled dialog, 3/3 identical): Find what [1198,614] rank1 logit -0.1053; Replace with [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Note reverse Find x=1198 differs from prior M770 token runs (x=1158) consistent with different retained token text `M826_OLD_TOKEN` (14 chars) still inside Find field GT [1086,602,226,21] (x up to 1312), in_gt/in_client true.
- Variable-length field inputs **12/12** `keyboard:sendinput_unicode` ok: forward Find typed_len 14 / Replace typed_len 8; reverse Find typed_len 8 / Replace typed_len 14; all match token_len.
- Replace All clicks 6/6 in_gt; msgbox safe each phase.
- Close predicted after Replace All/msgbox on still-open dialog: **6/6 in_gt/in_client pred [1486,742] rank1 logit 5.8576, close_clicked 6/6, dialog_closed_by_close 6/6** (forward 3/3 + reverse 3/3); new token text in dialog did not destabilize Close prediction.
- Disk semantic verification:
  - Forward exact `expected_forward` **3/3**: NEW=2/OLD=0 len47 sha `75d20ef14e8760c4a387ccb659f6fb4a2899dd3414c857aec675890be96d31e2`.
  - Reverse exact original **3/3**: OLD=2/NEW=0 len59 sha `d20e88bbd9d999f4346883e49e28aa52d515a48f573e915d3a182fe7e7d3b50d`.
  - After-kill exact original **3/3**; combined chain **3/3**; all criteria true (incl variable_token_lengths_14_8, original_len_59_expected_forward_len_47).

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified 6-step menu+ReplaceAll+Close (**Find Next excluded**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse was not achieved and is not retroactively claimed by M826; M809/M822/M824 evidence preserved.
- Variable-length token pair shows token-content/length variation works for this restricted task with M811 checkpoint; not a general OCR/typing claim.
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=8 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822 + M824 + M826).

## Next move
- M827 docs/offline: update capstone v3.9 note with M826 `826-ok` (variable-length token pair, 18/18 controls, Close 6/6, 12/12 variable-length SendInput fields, disk hashes, boundaries) and select next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries.
