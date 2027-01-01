# M830 Results — restricted live using M811 partial checkpoint: REVERSED 6-step menu Tools→Settings→View→Search→Edit→File + ReplaceAll reversible disk loop + predicted Close dialog_closed

- Date: 2027-01-01
- Verdict: **`830-ok`** (all criteria true; 3/3 trials full chain success; reversed menu 18/18; forward exact 3/3, reverse exact 3/3; Close 6/6 in_gt/clicked/dialog_closed; 12/12 fields sendinput_unicode).
- Live session: 1 (run start ~08:40:00; elapsed 171.9s; last_run 2027-01-01T08:10:24 → gap ~29m36s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 9→10).
- Evidence: `results/computer_use/m830_npp_reverse_menu_replaceall_close_guarded.json`; script `experiments/computer_use/m830_npp_reverse_menu_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m830_scratch/`; prereg `results/paper/M830_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Reversed menu order test: `MENU_SEQUENCE = ["Tools","Settings","View","Search","Edit","File"]` (all prior M809/M822/M824/M826/M828 used forward order File→Edit→Search→View→Settings→Tools); same protocol/GT/restore; View only in menu/main non-replace_dialog states.
- Route scope: 6-step menu + ReplaceAll reversible disk loop (M770_OLD/M770_NEW, 2 phases/trial) + predicted Close with M809-style timing after Replace All; **NO Find Next/NO clearing/NO focus restore**.
- Own NPP `-multiInst -nosession` + scratch ASCII `m830_live_doc.txt` (2×M770_OLD, len47 sha `7f39230c...`); desktop `[2560,1440]` OK; no existing user NPP; launched pids `[41948, 12952, 632]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`.

## Results (3 trials, 84 steps each; 56.56 / 56.09 / 55.94s; total 171.9s)
- Part 1: **reversed** 6-step menu `Tools→Settings→View→Search→Edit→File`: **strict/restored/pred_in_client/menu_opened 18/18**; each label Tools/Settings/View/Search/Edit/File 3/3 in_gt; preds Tools[386,34], Settings[330,34], View[142,34], Search[94,34], Edit[50,34], File[18,34]; pd_restore 0.00203–0.00491.
- Part 2: 2 phases/trial (`forward → reverse`): **6/6 phases ok**; all **18/18** dialog 3-control predictions in_gt/in_client:
  - Forward (3/3 identical): Find [1102,614] rank1 logit -0.1053; Replace [1102,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse (3/3 identical): Find [1158,614] rank1 logit -0.1053; Replace [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
- Fields **12/12** `keyboard:sendinput_unicode` typed_len 8 ok; ReplaceAll 6/6 in_gt; msgbox safe.
- Close predicted after Replace All/msgbox on still-open dialog: **6/6 in_gt/in_client pred [1486,742] rank1 logit 5.8576, close_clicked 6/6, dialog_closed_by_close 6/6** (forward 3/3 + reverse 3/3).
- Disk semantic verification:
  - Forward exact `expected_forward` **3/3** (NEW=2/OLD=0 len47 sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`).
  - Reverse exact original **3/3** (OLD=2/NEW=0 len47 sha `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`).
  - After-kill exact original **3/3**; combined chain **3/3**; all criteria true (incl reversed_menu_order_Tools_Settings_View_Search_Edit_File).

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified reversed 6-step menu+ReplaceAll+Close (**Find Next excluded**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse was not achieved and is not retroactively claimed by M830; M809/M822/M824/M826/M828 evidence preserved.
- Reversed menu order only shows order variation works for this checkpoint/menu set; not a general GUI claim.
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=10 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822 + M824 + M826 + M828 + M830).

## Next move
- M831 docs/offline: update capstone v3.9 note with M830 `830-ok` (reversed menu order 18/18, ReplaceAll 6/6, Close 6/6, disk hashes, boundaries) and select next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries.
