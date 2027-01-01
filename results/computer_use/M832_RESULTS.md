# M832 Results — restricted live using M811 partial checkpoint: INTERLEAVED chain File→Edit→Search → forward ReplaceAll+Close → View→Settings→Tools → reverse ReplaceAll+Close

- Date: 2027-01-01
- Verdict: **`832-ok`** (all criteria true; 3/3 trials interleaved chain full success; menu 18/18; forward exact 3/3, reverse exact 3/3; Close 6/6 in_gt/clicked/dialog_closed; 12/12 fields sendinput_unicode).
- Live session: 1 (run start ~10:09:19; elapsed 185.0s; last_run 2027-01-01T09:40:12 → gap ~29m07s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 10→11).
- Evidence: `results/computer_use/m832_npp_interleaved_menu_replaceall_close_guarded.json`; script `experiments/computer_use/m832_npp_interleaved_menu_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m832_scratch/`; prereg `results/paper/M832_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Interleaved chain order: PartA menu `File→Edit→Search` → PartB forward ReplaceAll+Close → PartC menu `View→Settings→Tools` → PartD reverse ReplaceAll+Close (same own NPP/doc); **NO Find Next/NO clearing/NO focus restore**.
- Tokens M770_OLD/M770_NEW; scratch ASCII `m832_live_doc.txt` 2×M770_OLD len47 sha `7f39230c...`; expected_forward len47 sha `9e78d289...`.
- Own NPP `-multiInst -nosession` + scratch; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[39712, 25760, 6752]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`.

## Results (3 trials, 84 steps each; 62.34 / 59.61 / 59.47s; total 185.0s)
- Interleaved execution verified in step_actions: `menu_t1s1..s3` (File/Edit/Search) → `replace_forward:ctrl_h..ctrl_s` → `menu_t1s4..s6` (View/Settings/Tools) → `replace_reverse:ctrl_h..ctrl_s` (all 3 trials).
- Menu: **strict/restored/pred_in_client/menu_opened 18/18**; each label File[18,34]/Edit[50,34]/Search[94,34]/View[142,34]/Settings[330,34]/Tools[386,34] 3/3 in_gt; pd_restore 0.00104–0.00542.
- Dialog 3-control predictions **18/18 in_gt/in_client** across 6 phases:
  - Forward: Find [1102,614] rank1 logit -0.1053; Replace [1102,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse: Find [1158,614] rank1 logit -0.1053; Replace [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
- Fields **12/12** `keyboard:sendinput_unicode` typed_len 8 ok; ReplaceAll 6/6 in_gt msgbox safe; Close **6/6 in_gt/clicked/dialog_closed** pred [1486,742] rank1 logit 5.8576 (fwd 3/3 + rev 3/3).
- Disk forward exact `expected_forward` **3/3** (len47 sha `9e78d289...`, NEW=2/OLD=0); reverse exact original **3/3** (len47 sha `7f39230c...`, OLD=2/NEW=0); after-kill original **3/3**; combined chain **3/3**; all criteria true (incl interleaved_menu_halves_File_Edit_Search_then_View_Settings_Tools).

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified interleaved 6-step menu+ReplaceAll+Close (**Find Next excluded**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse was not achieved and is not retroactively claimed by M832; M809/M822/M824/M826/M828/M830 evidence preserved.
- Interleaved chain only tests state switching between menu and disk feedback tasks for this checkpoint/control set; not a general GUI claim.
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=11 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822 + M824 + M826 + M828 + M830 + M832).

## Next move
- M833 docs/offline: update capstone v3.9 note with M832 `832-ok` (interleaved chain 18/18, ReplaceAll 6/6, Close 6/6, disk hashes, boundaries) and select next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries.
