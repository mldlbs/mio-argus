# M845 Results — restricted live using M811 partial checkpoint: canonical M832 interleaved chain + 2× reversible ReplaceAll loops (4 phases/trial)

- Date: 2027-01-01
- Verdict: **`845-ok`** — 3/3 trials full interleaved double-loop chain success; all criteria true (`criteria false []`).
- Live session: 1 (run start ~20:41:14; elapsed 246.8s; last_run 2027-01-01T20:11:08 → gap ~30m06s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 16→17).
- Evidence: `results/computer_use/m845_npp_interleaved_double_replaceall_close_guarded.json`; script `experiments/computer_use/m845_npp_interleaved_double_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m845_scratch/`; prereg `results/paper/M844_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Canonical interleaved + 2× reversible loops per trial: PartA menu first half `File→Edit→Search` → PartB loop-c1 `forward_c1+Close → reverse_c1+Close` → PartC menu second half `View→Settings→Tools` → PartD loop-c2 `forward_c2+Close → reverse_c2+Close` (same own NPP/doc); 4 phases/trial; NO Find Next/NO clearing/NO focus restore; canonical M832 launch protocol (no preflight added); no View/scrambled-order family blind repeat.
- Standard tokens: `M770_OLD`(8)→`M770_NEW`(8); own scratch ASCII `m845_live_doc.txt` = 3 lines CRLF `M770_OLD alpha`/`M770_OLD beta`/`keep M770 tail` (2×OLD, len47 sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`); expected_forward len47 sha256 `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`.
- Own NPP `-multiInst -nosession` + own scratch; desktop `[2560,1440]` OK; no existing user NPP at start; launched pids `[25028, 28076, 22292]` killed; alive `[]`, `npp_processes_after []`, `temp_txt_left []`, no visible NPP after.
- Zero clipboard use (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`; strict nonown0/guard0 kept (not relaxed).

## Results (T1 82.35s/114 steps; T2 80.49s/114 steps; T3 80.65s/114 steps; total 246.8s)
- T1/T2/T3: full chain success 3/3 — order verified per trial `menu_first_half → loop_c1 → menu_second_half → loop_c2`; phases `forward_c1 → reverse_c1 → forward_c2 → reverse_c2` (4/4 ok per trial, 12/12 total).
- Menu: strict/restored/pred_in_client/menu_opened **18/18**; each label File[18,34]/Edit[50,34]/Search[94,34]/View[142,34]/Settings[330,34]/Tools[386,34] **3/3 in_gt**; menu labels each 3/3.
- Dialog/ReplaceAll/Close: forward_c1 controls Find[1102,614]/Replace[1102,642]/ReplaceAll[1490,674]; reverse_c1 Find[1158,614]/Replace[1162,642]/ReplaceAll[1490,674]; forward_c2 Find[1162,614]/Replace[1158,642]/ReplaceAll[1490,674]; reverse_c2 Find[1158,614]/Replace[1162,642]/ReplaceAll[1490,674]; **dialog phase controls 36/36 in_gt**; ReplaceAll 12/12 in_gt; Close pred[1486,742] **12/12 in_gt/clicked/dialog_closed** (fwd 6/6 + rev 6/6).
- Inputs: **24/24 fields `keyboard:sendinput_unicode`** typed_len 8/8 (fwd OLD→NEW, rev NEW→OLD).
- Disk: forward exact `EXPECTED_FORWARD` **6/6** (len47 sha `9e78d289...`, OLD=0/NEW=2); reverse exact original **6/6** (len47 sha `7f39230c...`, OLD=2/NEW=0); after-kill original exact 3/3.
- Completion/guard: cleanup_ok true, guard_violations 0, nonown_new_windows_total 0, errors [], clipboard_touched false/paste=0/copy=0/api_calls=0, uia_input_calls=0, desktop [2560,1440].

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified canonical interleaved 6-step menu+ReplaceAll+Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M832 canonical interleaved, M839 variable-token, M841 punctuation-token and M843 space-token evidence preserved; M834 `834-partial` and M836 `836-partial` preserved as View/scrambled-order family negative/mixed assets; no blind repeat of that family.
- Canonical interleaved + 2× reversible ReplaceAll loops combination only tests this checkpoint/control set; not a general GUI claim; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/M839/M841/M843/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=17.

## Next move
- M846 docs/offline (0 train/0 collect/0 live/desktop untouched): consolidate M845 `845-ok` into capstone v3.9 note + report/GOAL/state; evaluate next distinct canonical-route lever/prereg or docs/offline consolidation; preserve boundaries and all old assets; check_status_numbers, commit/push, observer ingest.
