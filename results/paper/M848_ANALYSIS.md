# M848 Analysis — docs/offline consolidation of M847 `847-partial`, canonical fallback, and M849 component-fix prereg

- Date: 2027-01-01
- Mode: **docs/offline only** — 0 training, 0 collection, 0 live, desktop untouched; old results/checkpoints/vocab80 unchanged.
- Run start: 2027-01-01 23:39:02 vs last_run 2027-01-01T23:14:53 = 24m09s ≥20min (anti-jitter satisfied).
- Budget: 2027-01-01 train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=18 unchanged.

## 1. M847 `847-partial` audit (evidence verified)
- Evidence: `results/computer_use/m847_npp_interleaved_double_vartoken_replaceall_close_guarded.json` (159,068 bytes sha256 `075fdcf6e9a5b701468df852cc36c9f27ff248e228f315787cba41a8413f6cb3`); `results/computer_use/M847_RESULTS.md`; prereg `results/paper/M846_PREREG.md`.
- T1: 6.7s/9 steps; menu step1 `File` pred `[2,286]` NOT in_gt (`in_client=true`, `logit=-6.5775`, `gt_rank_masked=22358`, `gt_margin_to_masked_top1=-6.3986`, `base_stability_tries=1`) → gate blocked no blind click, T1 stopped at menu step1 (phases 0/4, after-kill original exact, cleanup_trial true).
- T2/T3: 76.77s/114 steps and 76.8s/114 steps full chain success; order `menu_first_half → loop_c1 → menu_second_half → loop_c2`, phases `forward_c1 → reverse_c1 → forward_c2 → reverse_c2`; menu 6/6 strict/restored each; forward/reverse controls in_gt; Close pred[1486,742] in_gt/clicked/dialog_closed; fields `keyboard:sendinput_unicode` typed_len fwd 14/8 rev 8/14; disk forward exact `75d20ef1...`, reverse exact `d20e88bb...`; after-kill original exact.
- Aggregates: combined_chain_trials 2/3; phase_ok_total 8/12; menu strict/restored 12/13; menu_pred_in_client 13/13; menu_opened 12/13; dialog controls 24/24 in_gt; Close 8/8; 16/16 fields; disk fwd/rev exact 4/6 each; after-kill 3/3; criteria false 22.
- Non-own guard: 2 system/Edge windows flagged — hwnd 3473788 `Shell_SecondaryTrayWnd` pid 9720 and hwnd 2164232 `EdgeUiInputTopWndClass` pid 9720; guard_violations=2, nonown_new_windows_total=4 (trial+global double-count), cleanup_ok=false because global_nonown_new_windows nonempty; non-own windows not touched/closed; own pids [25708,26664,25884] killed, alive [], npp_processes_after [], temp_txt_left [], cleanup_ok_trial 3/3 true.
- Output filename: raw JSON initially written under inherited name `..._double_replaceall...json`; content unchanged sha256 `075fdcf6...`; renamed to `..._double_vartoken_replaceall...json` and script OUT corrected before dry-run recheck.

## 2. Canonical fallback confirmation (evidence preserved)
- Canonical verified evidence: M832 `832-ok` (canonical interleaved chain, criteria false []), M839 `839-ok` (canonical interleaved + M826 variable tokens, 3/3), M841 `841-ok` (canonical interleaved + punctuation tokens, 3/3), M843 `843-ok` (canonical interleaved + space token + 4-line 3-occurrence, 3/3), M845 `845-ok` (canonical interleaved + 2× reversible loops, 3/3, 12/12 phases, order verified 3/3).
- M847 remains `847-partial`; no `847-ok` claim; no blind repeat per M846_PREREG partial branch. M834/M836 partials preserved; no blind repeat View/scrambled family.
- Checkpoint hash verified: `policy_gui_ground_m811_npp_v4.pt` 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`.
- `python experiments/paper/check_status_numbers.py` → `OK: 19 numbers and every cited file verified`.

## 3. Failure analysis (M847 T1 vs prior runs)
- T1 File mispred `[2,286]` with `base_stability_tries=1` is an initial-screen prediction failure before any menu click; the gate correctly blocked blind click. No action was taken at [2,286].
- Same coordinate `[2,286]` also appeared in M834 T1 View miss (rank 49589, base_stability_tries=1); both had no preflight stabilization at launch. M836 applied preflight stabilization (1.5s wait + own editor focus + 0.5s + double stable screenshot gate) and its T1 menu first step succeeded; M836's later partial was a different T3 View restore gate issue.
- Non-own system/Edge windows (pid 9720 `Shell_SecondaryTrayWnd` / `EdgeUiInputTopWndClass`) also appeared in M834 and M847; they are background OS/Edge UI, not own NPP, not touched; strict nonown0/guard0 is preserved (not relaxed). Their appearance is stochastic environment noise, not a policy action failure.

## 4. Route decision and M849 prereg (`M848_PREREG.md`)
- Do **not** blind repeat M847/View-scrambled family and do not relax guard0/nonown0.
- Select a targeted component fix: **M849 = M847 canonical interleaved + 2× reversible loops + M826 variable tokens + preflight stabilization** (1.5s wait → own editor focus caret-only → 0.5s → double stable screenshot gate, max 3 pairs, pixdiff ≤0.01), with preflight records 3/3 as an added criterion; no text input/no clipboard/no UIA in preflight; model/GT/criteria otherwise unchanged from M847.
- Fallback if M849 partial/again non-own guard: preserve negative asset, canonical M832/M839/M841/M843/M845 evidence remains canonical, docs/offline audit no blind repeat.

## 5. Honest boundaries
- NPP remains in-domain 7th open-source app (not held-out generalization); task remains specified canonical interleaved 6-step menu+ReplaceAll+Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched; M834/M836/M847 partials preserved; M815/M818/M820 Find Next reverse unachieved preserved; M809/M822/M824/M826/M828/M830/M832/M839/M841/M843/M845 evidence preserved.
- No clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 latency claim; not rerun Qwen.
