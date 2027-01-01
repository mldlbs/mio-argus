# M841 Results — restricted live using M811 partial checkpoint: canonical M832 interleaved chain + punctuation tokens `M841_OLD-TOKEN`(14)/`M841_NEW!`(9)

- Date: 2027-01-01
- Verdict: **`841-ok`** — 3/3 trials full canonical interleaved chain success; all criteria true (`criteria false []`).
- Live session: 1 (run start ~18:39:57; elapsed 169.5s; last_run 2027-01-01T18:10:45 → gap ~29m12s ≥20min; 0 training / 0 collection; today 2027-01-01 live_sessions_today 14→15).
- Evidence: `results/computer_use/m841_npp_interleaved_punctoken_replaceall_close_guarded.json`; script `experiments/computer_use/m841_npp_interleaved_punctoken_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m841_scratch/`; prereg `results/paper/M840_PREREG.md`.

## Setup and route scope
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run+live verified; NOT retroactively 811-ok/807-ok). Old M765 canonical and M807 untouched.
- Canonical M832 interleaved order: PartA menu `File→Edit→Search` → PartB forward ReplaceAll+Close → PartC menu `View→Settings→Tools` → PartD reverse ReplaceAll+Close (same own NPP/doc); NO Find Next/NO clearing/NO focus restore; canonical M832 launch protocol (no preflight added); no View/scrambled-order family blind repeat.
- Punctuation tokens: `M841_OLD-TOKEN`(14, contains `-`) → `M841_NEW!`(9, contains `!`); own scratch ASCII `m841_live_doc.txt` = 3 lines CRLF `M841_OLD-TOKEN alpha`/`M841_OLD-TOKEN beta`/`keep M841 tail` (2×OLD, len59 sha256 `ab9ad0ee2020a186fb494425641837817231cd09d617310a7c8fe76e24762895`); expected_forward len49 sha256 `3f2fb4eb7b1e85f8b1d8c859740af8a9ef58a965485d7810e575fa77145c8285`.
- Own NPP `-multiInst -nosession` + own scratch; desktop `[2560,1440]` OK; no existing user NPP at start; launched pids `[25360, 22656, 20800]` killed; alive `[]`, `npp_processes_after []`, `temp_txt_left []`, no visible NPP after.
- Zero clipboard use (`clipboard_touched=false`, paste/copy/api_calls=0, `content_never_logged=true`); `uia_input_calls=0`; no Ctrl+C readback gate / no OCR / no field readback; token input `keyboard:sendinput_unicode`; strict nonown0/guard0 kept (not relaxed).

## Results (T1 55.99s/84 steps; T2 55.14s/84 steps; T3 55.07s/84 steps; total 169.5s)
- T1/T2/T3: full chain success 3/3 — PartA File[18,34]/Edit[50,34]/Search[94,34] strict/restored/menu_opened; PartB forward ok (3 controls in_gt: Find[1102,614]/Replace[1102,642]/ReplaceAll[1490,674]); PartC View[142,34]/Settings[330,34]/Tools[386,34] strict/restored/menu_opened; PartD reverse ok (Find[1194,614]/Replace[1162,642]/ReplaceAll[1490,674]); Close pred[1486,742] in_gt/clicked/dialog_closed; disk forward exact `3f2fb4eb...`; reverse exact original `ab9ad0ee...`; after-kill original exact; cleanup true.
- Aggregates: combined_chain_trials **3/3**; menu_strict_trials 3/3; **menu_step_strict 18/18**; **menu_restored 18/18**; menu_pred_in_client 18/18; menu_opened 18/18; each menu label File/Edit/Search/View/Settings/Tools 3/3 in_gt; 6 phases dialog 3 controls 18/18 in_gt; ReplaceAll 6/6 in_gt; Close 6/6 in_gt/clicked/dialog_closed; **12/12 fields `keyboard:sendinput_unicode`** (forward typed_len 14/9, reverse 9/14; punctuation `-`/`!` included); disk forward exact `EXPECTED_FORWARD` 3/3 (len49 sha `3f2fb4eb...`, old_count 0/new_count 2); reverse exact original 3/3 (len59 sha `ab9ad0ee...`, old_count 2/new_count 0); after-kill exact original 3/3; punctuation_token_lengths_14_9 true; original_len_59_expected_forward_len_49 true; punctuation_chars_present_in_tokens true.
- Cleanup/guard: cleanup_ok true, guard_violations 0, nonown_new_windows_total 0, errors [], clipboard_touched false/paste=0/copy=0/api_calls=0, uia_input_calls=0, desktop [2560,1440].

## Honest boundaries
- NPP in-domain 7th open-source app targeted route, not held-out generalization; task remains specified canonical interleaved 6-step menu+ReplaceAll+Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M832 canonical interleaved evidence and M839 839-ok variable-token evidence preserved; M834 `834-partial` and M836 `836-partial` preserved as View/scrambled-order family negative/mixed assets; no blind repeat of that family.
- Canonical interleaved + punctuation token combination only tests this checkpoint/control set; not a general GUI claim; no clearing/focus restore/Find Next; no clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved; prior results M758/M768/M765/M767/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/M839/v3.4/v3.5/v3.6/v3.7/v3.8 preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
- Budget 2027-01-01: train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=15.

## Next move
- M842 docs/offline (0 train/0 collect/0 live/desktop untouched): consolidate M841 `841-ok` into capstone v3.9 note + report/GOAL/state; evaluate next distinct canonical-route lever/prereg or docs/offline consolidation; preserve boundaries and all old assets; check_status_numbers, commit/push, observer ingest.
