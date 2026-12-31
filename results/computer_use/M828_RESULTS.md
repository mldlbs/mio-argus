# M828 Results — restricted live using M811 partial checkpoint: 6-step menu incl Tools + variable-length token pair M826_OLD_TOKEN(14)/M826_NEW(8) × 2× reversible ReplaceAll disk loops (4 phases/trial) + predicted Close dialog_closed

- Date: 2027-01-01
- Verdict: **`828-ok`** (all criteria true; 3/3 trials × 4/4 phases = 12/12 phases full chain success; forward exact 6/6, reverse exact 6/6; Close 12/12 in_gt/clicked/dialog_closed; 24/24 variable-length SendInput Unicode fields).
- Live session: 1 (run start ~07:39:33; elapsed 239.0s; last_run 2027-01-01T07:10:22 → gap ~29m11s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 8→9).
- Evidence: `results/computer_use/m828_npp_6step_vartoken_double_replaceall_close_guarded.json`; script `experiments/computer_use/m828_npp_6step_vartoken_double_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m828_scratch/`; prereg `results/paper/M828_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Route scope: 6-step menu incl Tools + variable-length token pair `M826_OLD_TOKEN`(14)/`M826_NEW`(8) × 2× reversible ReplaceAll disk loops (4 phases/trial forward_c1/reverse_c1/forward_c2/reverse_c2) + predicted Close with M809-style timing after Replace All; **NO Find Next/NO clearing/NO focus restore**.
- Scratch ASCII `m828_live_doc.txt` = `M826_OLD_TOKEN alpha\r\nM826_OLD_TOKEN beta\r\nkeep M826 tail\r\n` (2×OLD, len59 sha `d20e88bbd9d999f4346883e49e28aa52d515a48f573e915d3a182fe7e7d3b50d`); expected forward = `M826_NEW alpha\r\nM826_NEW beta\r\nkeep M826 tail\r\n` (2×NEW, len47 sha `75d20ef14e8760c4a387ccb659f6fb4a2899dd3414c857aec675890be96d31e2`).
- Own NPP `-multiInst -nosession` + own scratch ASCII; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[31288, 26336, 21936]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`.

## Results (3 trials, 114 steps each; 78.71 / 78.52 / 78.47s; total 239.0s)
- Part 1: 6-step menu `File→Edit→Search→View→Settings→Tools`: **strict/restored/pred_in_client/menu_opened 18/18**; each menu label 3/3 in_gt; pd_restore 0.00176–0.00523.
- Part 2: 4 phases/trial (`forward_c1 → reverse_c1 → forward_c2 → reverse_c2`): **12/12 phases ok**; all **36/36** dialog 3-control predictions in_gt/in_client:
  - Forward_c1 (3/3 identical): Find [1102,614] rank1 logit -0.1053; Replace [1102,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse_c1 (3/3): Find [1198,614] rank1 logit -0.1053; Replace [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Forward_c2 (3/3): Find [1162,614] rank1 logit -0.1053; Replace [1198,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse_c2 (3/3): Find [1198,614] rank1 logit -0.1053; Replace [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
- Variable-length field inputs **24/24** `keyboard:sendinput_unicode` ok: forward Find typed_len 14 / Replace typed_len 8; reverse Find typed_len 8 / Replace typed_len 14; all match token_len.
- Replace All clicks 12/12 in_gt; msgbox safe each phase; Close predicted after Replace All/msgbox on still-open dialog: **12/12 in_gt/in_client pred [1486,742] rank1 logit 5.8576, close_clicked 12/12, dialog_closed_by_close 12/12** (forward 6/6 + reverse 6/6).
- Disk semantic verification:
  - Forward exact `expected_forward` **6/6** (NEW=2/OLD=0 len47 sha `75d20ef14e8760c4a387ccb659f6fb4a2899dd3414c857aec675890be96d31e2`).
  - Reverse exact original **6/6** (OLD=2/NEW=0 len59 sha `d20e88bbd9d999f4346883e49e28aa52d515a48f573e915d3a182fe7e7d3b50d`).
  - After-kill exact original **3/3**; combined chain **3/3**; all criteria true (incl variable_token_lengths_14_8, original_len_59_expected_forward_len_47).

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified 6-step menu+2× reversible ReplaceAll+Close (**Find Next excluded**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse was not achieved and is not retroactively claimed by M828; M809/M822/M824/M826 evidence preserved.
- Variable-length token pair shows token-content/length variation works for this restricted task with M811 checkpoint; not a general OCR/typing claim.
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=9 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822 + M824 + M826 + M828).

## Next move
- M829 docs/offline: update capstone v3.9 note with M828 `828-ok` (variable-length token × 2× loops, 12/12 phases, 36/36 controls, Close 12/12, 24/24 fields, disk hashes, boundaries) and select next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries.
