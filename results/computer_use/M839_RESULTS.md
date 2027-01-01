# M839 Results — restricted live using M811 partial checkpoint: canonical M832 interleaved chain + M826 variable-length tokens `M826_OLD_TOKEN`(14)/`M826_NEW`(8)

- Date: 2027-01-01
- Verdict: **`839-ok`** — 3/3 trials full canonical interleaved chain success; all criteria true (`criteria false []`).
- Live session: 1 (run start ~17:39:57; elapsed 170.5s; last_run 2027-01-01T17:10:50 → gap ~29m07s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 13→14).
- Evidence: `results/computer_use/m839_npp_interleaved_vartoken_replaceall_close_guarded.json`; script `experiments/computer_use/m839_npp_interleaved_vartoken_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m839_scratch/`; prereg `results/paper/M838_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Canonical M832 interleaved order: PartA menu `File→Edit→Search` → PartB forward ReplaceAll+Close → PartC menu `View→Settings→Tools` → PartD reverse ReplaceAll+Close (same own NPP/doc); NO Find Next/NO clearing/NO focus restore; canonical M832 launch protocol (no preflight added); no View/scrambled-order family blind repeat.
- Variable-length tokens: `M826_OLD_TOKEN`(14) → `M826_NEW`(8); own scratch ASCII `m839_live_doc.txt` = 3 lines CRLF `M826_OLD_TOKEN alpha`/`M826_OLD_TOKEN beta`/`keep M826 tail` (2×OLD, len59 sha256 `d20e88bbd9d999f4346883e49e28aa52d515a48f573e915d3a182fe7e7d3b50d`); expected_forward len47 sha256 `75d20ef14e8760c4a387ccb659f6fb4a2899dd3414c857aec675890be96d31e2`.
- Own NPP `-multiInst -nosession` + own scratch; desktop `[2560,1440]` OK; no existing user NPP at start; launched pids `[12196, 25452, 25920]` killed; alive `[]`, `npp_processes_after []`, `temp_txt_left []`, no visible NPP after.
- Zero clipboard use (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`; strict nonown0/guard0 kept (not relaxed).

## Results (T1 56.12s/84 steps; T2 55.39s/84 steps; T3 55.74s/84 steps; total 170.5s)
- T1/T2/T3: full chain success 3/3 — PartA File[18,34]/Edit[50,34]/Search[94,34] strict/restored/menu_opened; PartB forward ok (3 controls in_gt: Find[1102,614]/Replace[1102,642]/ReplaceAll[1490,674]); PartC View[142,34]/Settings[330,34]/Tools[386,34] strict/restored/menu_opened; PartD reverse ok (Find[1198,614]/Replace[1162,642]/ReplaceAll[1490,674]); Close pred[1486,742] in_gt/clicked/dialog_closed; disk forward exact `75d20ef1...`; reverse exact original `d20e88bb...`; after-kill original exact; cleanup true.
- Aggregates: combined_chain_trials **3/3**; menu_strict_trials 3/3; **menu_step_strict 18/18**; **menu_restored 18/18**; menu_pred_in_client 18/18; menu_opened 18/18; each menu label File/Edit/Search/View/Settings/Tools 3/3 in_gt; 6 phases dialog 3 controls 18/18 in_gt (forward/reverse controls all in_gt); ReplaceAll 6/6 in_gt; Close 6/6 in_gt/clicked/dialog_closed; **12/12 fields `keyboard:sendinput_unicode`** (forward typed_len 14/8, reverse 8/14); disk forward exact `EXPECTED_FORWARD` 3/3 (len47 sha `75d20ef1...`, old_count 0/new_count 2); reverse exact original 3/3 (len59 sha `d20e88bb...`, old_count 2/new_count 0); after-kill exact original 3/3; variable_token_lengths_14_8 true; original_len_59_expected_forward_len_47 true.
- Cleanup/guard: cleanup_ok true, guard_violations 0, nonown_new_windows_total 0, errors [], clipboard_touched false/paste=0/copy=0/api_calls=0, uia_input_calls=0, desktop [2560,1440].

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified canonical interleaved 6-step menu+ReplaceAll+Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M832 remains canonical interleaved-chain evidence; M834 `834-partial` and M836 `836-partial` preserved as View/scrambled-order family negative/mixed assets; no blind repeat of that family.
- Canonical interleaved + variable-length token combination only tests this checkpoint/control set; not a general GUI claim; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=14.

## Next move
- M840 docs/offline (0 train/0 collect/0 live/desktop untouched): consolidate M839 `839-ok` into capstone v3.9 note + report/GOAL/state; evaluate next safe distinct canonical-route lever/prereg or docs/offline consolidation; preserve boundaries and all old assets; check_status_numbers, commit/push, observer ingest.
