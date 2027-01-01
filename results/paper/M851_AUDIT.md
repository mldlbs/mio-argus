# M851 Audit — docs/offline evidence audit / claim-gap consolidation during live route pause

- Date: 2027-01-02
- Mode: **docs/offline only** — 0 training, 0 collection, 0 live, desktop untouched; old results/checkpoints/vocab80 unchanged; live incremental NPP loops remain paused.
- Run start: 2027-01-02 01:08:57 vs last_run 2027-01-02T00:40:42 = 28m15s ≥20min (anti-jitter satisfied).
- Budget: 2027-01-02 train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=1 unchanged.

## 1. Canonical evidence audit (M811 partial checkpoint: 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; 188,588 params)
| Run | Verdict | Criteria false | Chain | Menu | Dialog controls / Close | Fields sendinput_unicode | Disk exact (fwd / rev / after-kill) | JSON sha256 |
|---|---|---|---|---|---|---|---|---|
| M832 | `832-ok` | [] | 3/3 | 18/18 | 18/18 in_gt; Close 6/6 | 12/12 typed_len 8/8 | 3/3 fwd len47 `9e78d289...`; 3/3 rev len47 `7f39230c...`; 3/3 | `fb306a9fdc11b9562bbb4295cb80b04d1b4abd402e8af01553517a9d937e379e` |
| M839 | `839-ok` | [] | 3/3 | 18/18 | 18/18 in_gt; Close 6/6 | 12/12 fwd 14/8 rev 8/14 | 3/3 fwd len47 `75d20ef1...`; 3/3 rev len59 `d20e88bb...`; 3/3 | `8dfb8cd5b7cd16203ce21cef245e36d39f68a408f64b1d5802f2f0c44e1fd7f1` |
| M841 | `841-ok` | [] | 3/3 | 18/18 | 18/18 in_gt; Close 6/6 | 12/12 fwd 14/9 rev 9/14 | 3/3 fwd len49 `3f2fb4eb...`; 3/3 rev len59 `ab9ad0ee...`; 3/3 | `1c88f559361e9977f9c70088cc3bc0d8518f078662313549d75ce3a10e7f8058` |
| M843 | `843-ok` | [] | 3/3 | 18/18 | 18/18 in_gt; Close 6/6 | 12/12 fwd 14/9 rev 9/14 | 3/3 fwd len66 `b014bc56...`; 3/3 rev len81 `f377a1ed...`; 3/3 | `f44cba4c80539808fcb47a927ed330b480892be222b2b7e301b8a9f01d196ab6` |
| M845 | `845-ok` | [] | 3/3 | 18/18 | 36/36 in_gt; Close 12/12 | 24/24 typed_len 8/8 | 6/6 fwd len47 `9e78d289...`; 6/6 rev len47 `7f39230c...`; 3/3 | `0657d69946a56d5c88e42bf8015cae11995206bdda96ee2dda05970ce205cd32` |

- All five canonical results have `criteria false []`, cleanup_ok true, guard_violations 0, nonown_new_windows_total 0, errors [], alive_launched_pids_after [], temp_txt_left [].
- M839/M841/M843 token/hash pairs verified: M826 14/8 (`d20e88bb...`/`75d20ef1...`), M841 14/9 (`ab9ad0ee...`/`3f2fb4eb...`), M843 14/9 3-occurrence (`f377a1ed...`/`b014bc56...`).
- Canonical evidence remains bounded: M811/M807 checkpoints remain partial (M811 Replace button 0/4); no retroactive 811-ok/807-ok; old M765 v2 canonical untouched.

## 2. Partial/negative asset inventory (preserved, no retroactive ok)
| Asset | Verdict | Key failure/block | Metrics | Criteria false / notes |
|---|---|---|---|---|
| M815 (`m815_npp_6step_empty_dialog_pred_findnext_replaceall_close_guarded.json`, attempt1_partial retained) | `partial` | Find Next reverse 0/6; reverse disk 0/3 | forward 3/3; menu 18/18; Close 3/6 | criterion false; cleanup true guard0 |
| M818 (`m818_npp_6step_reverse_clear_empty_dialog_pred_findnext_replaceall_close_guarded.json`) | `partial` | Find Next reverse 0/3; cleared Find/Replace swapped | preclear 9/9, clear 6/6, forward 3/3, reverse 0/3 | cleanup true guard0 |
| M820 (`m820_npp_6step_reverse_clear_focus_find_empty_dialog_pred_findnext_replaceall_close_guarded.json`) | `partial` | Find Next reverse 0/3; Close pred missed logit4.1064 rank36 | preclear 9/9, clear 6/6, focus restore 3/3, forward 3/3 | cleanup true guard0 |
| M834 (`m834_npp_scrambled_interleaved_menu_replaceall_close_guarded.json`) | `834-partial` | T1 View pred[2,286] NOT in_gt rank49589; 2 system/Edge windows | chain 2/3; menu 15/16; Close 6/6; disk 3/3 each | 9 criteria false; guard2/nonown4/cleanup false; non-own untouched |
| M836 (`m836_npp_preflight_scrambled_interleaved_menu_replaceall_close_guarded.json`) | `836-partial` | T1/T2 success; T3 View restore pd_restore 0.28886 | preflight3/3; chain 2/3; menu 17/18; Close 6/6; disk 3/3 each | 2 criteria false (menu strict/restored); guard0 nonown0 cleanup true |
| M847 (`m847_npp_interleaved_double_vartoken_replaceall_close_guarded.json`) | `847-partial` | T1 File pred[2,286] NOT in_gt rank22358; 2 system/Edge windows | chain 2/3; phase 8/12; Close 8/8; disk 4/6 each | 22 criteria false; guard2/nonown4/cleanup false; non-own untouched |
| M849 (`m849_npp_preflight_interleaved_double_vartoken_replaceall_close_guarded.json`) | `849-partial` | functional all true; strict guard failed on 2 system/Edge windows | preflight3/3; chain 3/3; phase 12/12; menu 18/18; Close 12/12; disk 6/6 each | 3 criteria false only cleanup/guard/nonown; guard2/nonown4/cleanup false; non-own untouched |
| Firefox route closed | negative assets retained (M783/M786/M791) | v1 49/84, v2 56/84, ensemble 62/84 <80% | no Firefox live | not added to app count |

- Recurring non-own background windows: pid 9720 `Shell_SecondaryTrayWnd` + `EdgeUiInputTopWndClass` appeared in M834, M847, M849; strict nonown0/guard0 not relaxed/whitelisted; non-own windows not touched/closed; all own NPP pids killed and temp removed.
- M849 preflight component fix resolved M847 T1 initial screen File miss, but strict guard noise keeps it partial; route remains paused for live incremental NPP loops on this noisy desktop session.

## 3. Claim-gap audit (honesty boundaries)
- **7 apps / 28 targets**: NPP remains in-domain 7th open-source app, not held-out generalization; canonical NPP tasks are restricted specified 6-step menu+ReplaceAll+Close (Find Next excluded; Replace button/other controls/general GUI not covered). M832/M839/M841/M843/M845 deepen in-domain task variants only; no new app/generalization claim.
- **10¹⁰ parity**: no local 10¹⁰ weights, offline parity untested; do not claim 10¹⁰ match; Qwen 8B not rerun as 10¹⁰ proxy.
- **1/100 cost/latency**: not claimed; infer times only reported in evidence; no live latency/cost parity claim.
- **Broad H'**: unproven; screenshot-only general GUI unsolved; synthetic Unicode keyboard events (SendInput) are not pixel typing/not OS-level pure screenshot end-to-end; disk semantic verifier is sole post-input verifier; no pre-click field readback; no clipboard/no UIA/no OCR; Close predicted on still-open dialog after Replace All, clicked after prediction timings recorded.
- **Route pause**: live incremental NPP loop/order attempts paused on noisy desktop session; any future resume requires new prereg with new route rationale and clean non-own-window environment; strict nonown0/guard0 mandatory; no blind repeat M849/View-scrambled family.
- All old results/checkpoints/vocab80/M758/M767/M768/M771/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/M813/M815/M818/M820/M822/M824/M826/M828/M830/M832/M834/M836/M839/M841/M843/M845/M847/M849/v3.4-v3.8 preserved.

## 4. Verification
- `python experiments/paper/check_status_numbers.py` → `OK: 19 numbers and every cited file verified`.
- All canonical JSONs above present and SHA256 verified; all partial/negative JSONs present; checkpoint hash verified; no live/train/collect in M851.
