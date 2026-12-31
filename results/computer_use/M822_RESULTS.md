# M822 Results — restricted live using M811 partial checkpoint, route change drop Find Next: 6-step menu incl Tools + ReplaceAll + predicted Close (M809-style Close timing after Replace All)

- Date: 2027-01-01
- Verdict: **`822-ok`** (all criteria true; 3/3 trials full chain success; forward+reverse disk exact; Close 6/6 in_gt/clicked/dialog_closed).
- Live session: 1 (run start ~04:39:54; elapsed 172.2s; last_run 2027-01-01T04:10:34 → gap ~29m20s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 5→6).
- Evidence: `results/computer_use/m822_npp_6step_sendinput_replaceall_close_guarded.json`; script `experiments/computer_use/m822_npp_6step_sendinput_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m822_scratch/`; prereg `results/paper/M821_PREREG.md`.

## Route change and setup
- Route change (per `M821_PREREG.md` §5 after M820 `820-partial`): **drop Find Next**; task reduced to specified 6-step menu incl Tools + ReplaceAll + predicted Close; **NO Find Next predictions/clicks; NO clearing/focus restore**. Close predicted on still-open Replace dialog screenshot **after Replace All/msgbox** (M809-style timing) then clicked and verified `dialog_closed_by_close`.
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Own NPP `-multiInst -nosession` + own scratch ASCII `m822_live_doc.txt`; desktop `[2560,1440]` OK; no existing user NPP; launched pids `[41168, 38684, 42416]` killed; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- No clipboard use at all (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR; token input `keyboard:sendinput_unicode` (12/12 fields).

## Results (3 trials, 84 steps each; 56.72 / 56.13 / 56.00s; total 172.2s)
- Part 1: 6-step menu `File→Edit→Search→View→Settings→Tools`: **strict/restored/pred_in_client/menu_opened 18/18**; each menu label 3/3 in_gt; pd_restore 0.00173–0.00462.
- Dialog 3 controls (Find what:/Replace with:/Replace All) predictions **18/18 in_gt/in_client** across 6 phases:
  - Forward (empty dialog, 3/3 identical): Find what [1102,614] rank1 logit -0.1053; Replace with [1102,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
  - Reverse (reopened pre-filled dialog, 3/3 identical): Find what [1158,614] rank1 logit -0.1053; Replace with [1162,642] rank1 logit 0.0595; Replace All [1490,674] rank1 logit 2.9125.
- Field inputs: **12/12** `keyboard:sendinput_unicode` typed_len 8 ok (forward 6/6 + reverse 6/6).
- Replace All clicks: forward 3/3 + reverse 3/3; msgbox safe each phase.
- **Close predictions after Replace All (still-open dialog screenshot): 6/6 in_gt/in_client, clicked, `dialog_closed_by_close` true**; pred [1486,742] rank1 logit 5.8576 all 6 phases. (Raw JSON close dict from the M809 template records pred_xy/in_gt/in_client/logit/rank/clicked/dialog_closed_by_close; explicit `prediction_timing` key was not emitted into each close dict, but the executed code path takes the stable screenshot after Replace All/msgbox and before clicking Close; criteria key `close_prediction_timing_after_replace_all_still_open_dialog=true`.)
- Disk forward exact `expected_forward` **3/3** (NEW=2/OLD=0 len47 sha `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`); reverse exact original **3/3** (OLD=2/NEW=0 len47 sha `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`); after-kill original exact **3/3**.
- Combined chain **3/3**; all criteria true: gate M821_PREREG, trials 3, no training/collection, no Find Next predictions/clicks, no clearing/focus restore, Close timing, combined chain ≥2, forward/reverse disk ≥2, after-kill ≥2, menu strict/restored/pred_in_client/menu_opened 18/18, menu labels each 3/3, all executed predictions in_gt, forward/reverse controls in_gt, forward/reverse Close all 3/3, ReplaceAll predictions 6/6 in_gt, input_method all sendinput_unicode, clipboard untouched (0 API), uia_input_calls 0, cleanup_ok, guard 0, nonown 0, errors[].

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task reduced to specified 6-step menu+ReplaceAll+Close (**Find Next dropped**; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M815/M818/M820 Find Next reverse phase was not achieved (M815 forward-only partial; M818 clear-only partial; M820 focus-restore partial with reverse Close miss); these conclusions are preserved and are **not** retroactively claimed by M822 success. M809 `809-ok` evidence preserved (different M807 checkpoint).
- Close predicted on still-open dialog after Replace All, clicked after prediction; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=6 (M813 + M815 attempt1 + M815 attempt2 + M818 + M820 + M822).

## Next move
- M823 docs/offline capstone v3.9 addendum consolidating M822 `822-ok` with clear task/boundary statements (drop Find Next; M811/M807 partial checkpoints; Find Next reverse unachieved; NPP in-domain only; 10¹⁰ untested) and selecting the next safe lever/prereg (0 train/0 collect/0 live/desktop untouched); preserve all old evidence/checkpoints/boundaries; no blind repeats.
