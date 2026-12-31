# M824 Results — restricted live using M811 partial checkpoint: 6-step menu incl Tools + 2× reversible ReplaceAll disk closed loops (4 phases/trial) + predicted Close dialog_closed

- Date: 2027-01-01
- Verdict: **`824-ok`** (all criteria true after derived-aggregation postprocess; 3/3 trials × 4/4 phases full chain success; forward exact 6/6, reverse exact 6/6, Close 12/12 in_gt/clicked/dialog_closed, 24/24 fields sendinput_unicode).
- Live session: 1 (run start ~05:41:32; elapsed 235.4s; last_run 2027-01-01T05:11:54 → gap ~29m38s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 6→7).
- Evidence: `results/computer_use/m824_npp_6step_double_replaceall_close_cycle_guarded.json`; script `experiments/computer_use/m824_npp_6step_double_replaceall_close_cycle_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m824_scratch/`; prereg `results/paper/M824_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Route scope (from M822 822-ok): 6-step menu incl Tools + 2× reversible ReplaceAll disk closed loops + predicted Close with M809-style timing after Replace All; **NO Find Next predictions/clicks; NO clearing/focus restore**.
- Own NPP `-multiInst -nosession` + own scratch ASCII `m824_live_doc.txt`; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[41360, 38812, 28088]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode` (24/24 fields).

## Results (3 trials, 114 steps each; 77.63 / 77.23 / 77.25s; total 235.4s)
- Part 1: 6-step menu `File→Edit→Search→View→Settings→Tools`: **strict/restored/pred_in_client/menu_opened 18/18**; each menu label 3/3 in_gt; pd_restore 0.00160–0.00551.
- Part 2: 4 phases/trial (`forward_c1 → reverse_c1 → forward_c2 → reverse_c2`): **12/12 phases ok**; all 36/36 dialog 3-control predictions in_gt/in_client (Find what:/Replace with:/Replace All across 12 phases); ReplaceAll 12/12 in_gt rank1 logit 2.9125 pred [1490,674].
  - Forward phase predictions (6/6): Find what rank1 logit -0.1053 (c1 [1102,614]; c2 [1162,614]); Replace with rank1 logit 0.0595 (c1 [1102,642]; c2 [1158,642]); Replace All [1490,674] rank1 logit 2.9125; all in_gt/in_client.
  - Reverse phase predictions (6/6): Find what [1158,614] rank1 logit -0.1053; Replace with [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125; all in_gt/in_client.
- Field inputs **24/24** `keyboard:sendinput_unicode` typed_len 8 ok (4 phases × 2 fields × 3 trials).
- Replace All clicks 12/12; msgbox safe each phase; Close predicted after Replace All/msgbox on still-open dialog: **12/12 in_gt/in_client pred [1486,742] rank1 logit 5.8576, close_clicked 12/12, dialog_closed_by_close 12/12** (forward 6/6 + reverse 6/6).
- Disk semantic verification:
  - Forward exact `expected_forward` **6/6** (cycle1+cycle2 ×3): NEW=2/OLD=0 len47 sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`.
  - Reverse exact original **6/6** (cycle1+cycle2 ×3): OLD=2/NEW=0 len47 sha `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`.
  - After-kill exact original **3/3**; combined chain **3/3**; all criteria true.
- **Derived aggregation bug disclosure (honest)**: the raw live run stored Close dicts from the M809 template with key `close_clicked=true` and `dialog_closed_by_close=true` (12/12, pred [1486,742] rank1 logit 5.8576), and every trial phase already had `ok=true`, `disk_ok=true`, `close_ok=true`, trial success=true. My new M824 aggregate initially read `cl.get("clicked")` (None) instead of `close_clicked`, so the first printed verdict was partial only due to `close_ok_12`/forward/reverse close derived counts 0. Script key fixed; derived `close_checked`/criteria/summary/verdict recomputed from stored raw fields (`meta.postprocess_note` added); raw trials/predictions/close/disk/inputs unchanged. All criteria true → `824-ok`.

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified 6-step menu+2× reversible ReplaceAll+Close (**Find Next excluded**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse was not achieved and is not retroactively claimed by M824; M809/M822 evidence preserved (different checkpoints/independent results).
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=7 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822 + M824).

## Next move
- M825 docs/offline: update capstone v3.9 addendum/note with M824 `824-ok` (2× reversible ReplaceAll cycles 12/12 phases, 36/36 controls, Close 12/12, 24/24 fields sendinput_unicode, derived aggregation postprocess disclosure, boundaries) and select next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries.
