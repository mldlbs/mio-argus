# M850 Analysis — docs/offline consolidation of M849 `849-partial`, strict-guard noise analysis, and route pause decision

- Date: 2027-01-02
- Mode: **docs/offline only** — 0 training, 0 collection, 0 live, desktop untouched; old results/checkpoints/vocab80 unchanged.
- Run start: 2027-01-02 00:38:59 vs last_run 2027-01-02T00:16:45 = 22m14s ≥20min (anti-jitter satisfied).
- Budget: 2027-01-02 train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=1 unchanged.

## 1. M849 `849-partial` evidence audit
- Evidence: `results/computer_use/m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.json` (232,793 bytes sha256 `06079d488139c643f39f54981615607b92c3761d1ac8bae70f1d71893dc62de3`); `results/computer_use/M849_RESULTS.md`; prereg `results/paper/M848_PREREG.md`.
- Functional criteria all true: preflight 3/3 (T1 focus True double_stable True pairs1 tries[1,1] pd0.00151 sec4.66; T2 pd0.00163 sec4.62; T3 pd0.00251 sec4.61); 3/3 trials full chain; order verified True; phase_ok_total 12/12; menu 18/18; dialog phase controls 36/36 in_gt; ReplaceAll 12/12; Close 12/12; 24/24 fields `keyboard:sendinput_unicode` typed_len fwd 14/8 rev 8/14; disk forward exact 6/6 len47 sha `75d20ef1...`, reverse exact 6/6 len59 sha `d20e88bb...`; after-kill 3/3.
- Preflight fixed the observed M847 T1 initial-screen File miss: T1 File pred [18,34] strict true.
- Strict guard failure: 2 system/Edge non-own windows flagged (hwnd 1180032 `Shell_SecondaryTrayWnd` pid 9720; hwnd 918944 `EdgeUiInputTopWndClass` pid 9720) → `guard_violations=2`, `nonown_new_windows_total=4`, `cleanup_ok=false`; criteria false only `cleanup_ok`, `guard_violations_zero`, `nonown_new_windows_zero`.
- Own cleanup: launched pids [13872,21736,29128] killed; alive []; npp_processes_after []; temp_txt_left []; cleanup_ok_trial 3/3 true. Non-own windows not touched/closed.

## 2. Guard-noise recurrence analysis
- Same pid 9720 background classes (`Shell_SecondaryTrayWnd` + `EdgeUiInputTopWndClass`, empty titles) occurred in:
  - M834 `834-partial`: hwnd 3080572 / 394672; guard2/nonown4/cleanup false; also T1 View initial miss.
  - M847 `847-partial`: hwnd 3473788 / 2164232; guard2/nonown4/cleanup false; also T1 File initial miss.
  - M849 `849-partial`: hwnd 1180032 / 918944; guard2/nonown4/cleanup false; all functional criteria true.
- These are background OS/Edge UI windows, not own NPP windows; they appear stochastically during trials and trigger the strict non-full-own guard. Strict nonown0/guard0 is preserved (not relaxed, no whitelist, no touching/closing of non-own windows). Because the guard criterion is part of `849-ok`, M849 remains `partial` despite functional all-true.

## 3. Canonical fallback confirmation (evidence preserved)
- Verified canonical evidence: M832 `832-ok`, M839 `839-ok`, M841 `841-ok`, M843 `843-ok`, M845 `845-ok` (all criteria false []); M815/M818/M820 Find Next reverse partials preserved; M834/M836/M847/M849 partials preserved, no retroactive ok claims.
- Checkpoint hash verified: `policy_gui_ground_m811_npp_v4.pt` 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`.
- `python experiments/paper/check_status_numbers.py` → `OK: 19 numbers and every cited file verified`.

## 4. Route decision: pause live NPP incremental loops; docs/offline evidence audit
- Do not blind repeat M849/M847/View-scrambled family; do not relax strict nonown0/guard0.
- M849 functional all-true shows the preflight component fix worked for T1 initial screen, but background system/Edge window noise repeatedly causes strict-guard partials in this desktop session. Repeated live incremental NPP loop attempts add little new capability evidence and risk burning budget on environment noise.
- Decision: **pause further live incremental NPP loop/order attempts on this noisy desktop session**; next step M851 is docs/offline evidence audit/claim-gap consolidation (0 train/0 collect/0 live/desktop untouched), preserving canonical fallback evidence and all boundaries. Any future live resume requires a new prereg with new route rationale and a clean non-own-window environment; strict nonown0/guard0 remains mandatory.

## 5. Honest boundaries
- NPP remains in-domain 7th open-source app (not held-out generalization); task remains specified canonical interleaved 6-step menu+ReplaceAll+Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched; M849 remains 849-partial no 849-ok claim; M832/M839/M841/M843/M845 evidence preserved; M834/M836/M847 preserved.
- No clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved; 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 live latency claim; not rerun Qwen.
