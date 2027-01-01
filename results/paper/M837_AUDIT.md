# M837 Audit — docs/offline evidence audit + canonical M832 `832-ok` fallback after M836 `836-partial`

- Date: 2027-01-01
- Mode: **docs/offline only** — 0 training, 0 collection, 0 live, desktop untouched; old results/checkpoints/vocab80 unchanged.
- Run start: 2027-01-01 16:38:54 vs last_run 2027-01-01T16:14:42 = 24m12s ≥20min (anti-jitter satisfied).
- Budget: 2027-01-01 train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=13 unchanged.

## 1. Canonical fallback confirmation (M832 `832-ok`)
- Evidence: `results/computer_use/m832_npp_interleaved_menu_replaceall_close_guarded.json` (verdict `832-ok`, size 90,628 bytes); `results/computer_use/M832_RESULTS.md`; script `experiments/computer_use/m832_npp_interleaved_menu_replaceall_close_guarded.py`; prereg `results/paper/M832_PREREG.md`.
- Verified from JSON: combined_chain_trials 3/3; menu_step_strict 18/18; menu_restored 18/18; menu_pred_in_client 18/18; menu_opened 18/18; replace_all_in_gt 6/6; close_ok 6/6; forward_disk_ok 3/3; reverse_disk_ok 3/3; after_kill_ok 3/3; cleanup_ok true; guard_violations 0; nonown_new_windows_total 0; errors []; criteria false [].
- M832 remains the verified canonical interleaved-chain evidence: M811 partial checkpoint 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; 188,588 params; interleaved chain `File→Edit→Search` → forward ReplaceAll+Close → `View→Settings→Tools` → reverse ReplaceAll+Close; M811/M807 still partial and NOT retroactively 811-ok/807-ok.

## 2. Partial negative evidence preserved (no retroactive ok claims)
| Run | Verdict | Chain | Menu strict/restored | Preflight | Dialog/Close | Disk fwd/rev/after-kill | Cleanup/guard/nonown/errors | Live | Criteria false |
|---|---|---|---|---|---|---|---|---|---|
| M832 | `832-ok` (canonical) | 3/3 | 18/18 / 18/18 | n/a | 18/18 in_gt; Close 6/6 | 3/3 / 3/3 / 3/3 | true / 0 / 0 / [] | 11 | [] |
| M834 | `834-partial` | 2/3 (T1 View first-step pred fail) | 15/16 / 15/16 | n/a | 18/18 in_gt; Close 6/6 | 3/3 / 3/3 / 3/3 | false / 2 / 4 / [] | 12 | menu_step_strict_eq_18, menu_restored_eq_18, menu_pred_in_client_eq_18, menu_opened_eq_18, menu_labels_each_3_in_gt, all_executed_predictions_in_gt, cleanup_ok, guard_violations_zero, nonown_new_windows_zero |
| M836 | `836-partial` | 2/3 (T3 View restore gate fail) | 17/18 / 17/18 | 3/3 | 18/18 in_gt; Close 6/6 | 3/3 / 3/3 / 3/3 | true / 0 / 0 / [] | 13 | menu_step_strict_eq_18, menu_restored_eq_18 |

- M834: T1 first-step View pred[2,286] NOT in_gt (logit -3.765, gt_rank_masked 49589, gt_margin_to_masked_top1 -7.4956, base_stability_tries 1) → gate blocked no blind click; PartA stopped; PartB forward, PartC Settings/Search/Edit, PartD reverse still executed and succeeded. 2 background system/Edge non-own windows (hwnd 3080572 `Shell_SecondaryTrayWnd` pid 9720; hwnd 394672 `EdgeUiInputTopWndClass` pid 9720) not touched; own pids [24860,25296,23612] killed, temp removed.
- M836: preflight 3/3 (pairs 1, tries [1,1], pd 0.0023/0.0007/0.00073, sec 4.72/4.70/4.69); T1/T2 full chain success; T3 View pred[142,34] in_gt/in_client/rank1 logit 4.9192, clicked/menu_opened true, restore_attempts 3, pd_restore 0.28886 > 0.05 → restored false strict false (failure `menu_step4:View:not_restored`); forward/reverse Close/disk all succeeded 3/3; own pids [11252,10064,19080] killed, temp removed.
- Neither M834 nor M836 is claimed as `834-ok`/`836-ok`; both are preserved as partial in-domain negative/mixed evidence.

## 3. Hash/byte audit (verified this run)
- M811 partial checkpoint: 759,973 bytes, sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`.
- Original NPP scratch text `M770_OLD alpha\r\nM770_OLD beta\r\nkeep M770 tail\r\n`: len 47, sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`.
- Expected forward text `M770_NEW alpha\r\nM770_NEW beta\r\nkeep M770 tail\r\n`: len 47, sha256 `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`.
- M832/M834/M836 JSON evidence retains forward exact 3/3 and reverse exact 3/3 against these hashes; old M765 canonical, M807/M811 partial checkpoints, vocab80 and all prior results unchanged.
- `python experiments/paper/check_status_numbers.py` → `OK: 19 numbers and every cited file verified`.

## 4. Route status decision after two View/scrambled-order partials
- **Fallback canonical**: M832 `832-ok` is confirmed as the canonical interleaved-chain evidence; no replacement claim by M834/M836.
- **Pause/close blind repeats**: M834 and M836 are two partials in the View/scrambled-order family (M834 T1 View initial-step pred fail; M836 T3 View restore gate fail). Per M836_PREREG partial branch and §5, **do not blind repeat** this route/order family.
- **Preserve negative assets**: M834/M836 JSON/MD/scripts/screens remain retained; no old asset overwritten or deleted.
- **Next safe lever rule**: any future live lever requires a distinct new prereg with a new route rationale; no blind repetition of failed View/scrambled-order family; no new live/train/collect in M837.

## 5. Honest boundaries
- NPP remains in-domain 7th open-source app (not held-out generalization); task remains specified interleaved/scrambled 6-step menu + ReplaceAll + Close (Find Next excluded; does not cover Replace button or other controls/general GUI).
- M811/M807 checkpoints remain partial (not retroactively 811-ok/807-ok); old M765 canonical untouched.
- M836 partial and M834 partial preserved; M815/M818/M820 Find Next reverse unachieved preserved; M809/M822/M824/M826/M828/M830/M832 evidence preserved.
- No clipboard/no UIA/no OCR/no field readback; disk semantic verifier sole post-input verifier; synthetic Unicode keyboard events not pixel typing/not OS-level pure screenshot end-to-end; Close predicted on still-open dialog after Replace All, clicked after prediction.
- Firefox route closed negative assets preserved (M783/M786/M791; no live/not added app count); M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/v3.4/v3.5/v3.6/v3.7/v3.8 preserved.
- 10¹⁰ offline parity untested; broad H' unproven; screenshot-only general GUI unsolved; no 1/100 latency claim; not rerun Qwen.
