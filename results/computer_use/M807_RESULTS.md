# M807 Results — Notepad++ recipe v3 capability-targeted offline training + fresh M764 offline eval (0 collection / 0 live / desktop untouched)

- Date: 2026-12-31
- Verdict: **`807-partial`** per `results/paper/M806_PREREG.md` criteria (not `807-ok`).
- Run: 1 offline train run (start ~21:11:48 local; elapsed 340.4s; train 220.5s, eval 116.0s; last_run 2026-12-31T20:41:10 → gap 30m38s ≥20min; 0 collection / 0 live / desktop untouched).
- Evidence: `results/computer_use/m807_npp_crop_v3.json`; script `experiments/computer_use/m807_npp_expert_v3_targeted.py`; new checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m807_npp_v3.pt` (759,973 bytes, sha256 `59a7d9817a82ce3c189fcff9946d7aa29d4227f4caedb49f78cdd8b536ea3f90`).
- Old canonical `policy_gui_ground_m765_npp_v2.pt` untouched (759,781 bytes).

## Setup (fixed prereg config; no eval selection)
- Data (existing only, 0 new collection): train M761 40 screens + M696 NPP 4 screens = 44 screens / 288 rows; eval-only fresh M764 40 screens / 264 pairs (240 key menu + 24 replace dialog: Tools 40, Replace All 4, Find Next 4, Close 4; no path/sha overlap).
- Model: `GuiGroundV5(12)` = **188,588 params ≤10⁸**; seed 0; split=fresh.
- Targeted fixed config vs M765 v2: epochs 100 (was 70); batch 32; Adam lr 1e-3; mild aug/edge pad≤64/BCE same; rare-label oversampling ≥40 rows/label/epoch for Tools/Find Next/Close (others ≥15; fresh epoch 398 crops, extra 110; rare counts Tools 43, Find Next 40, Close 40); per-sample pos_weight 25 for Find Next/Close else 20; max_train_ann_per_ep 2000; single fresh eval after 100 epochs. Dry-check passed (params/split/oversample/edge/new paths verified).
- Safety/budget: 1 train run; 0 collection/0 live/desktop untouched; only new checkpoint/output written; old M765/old results/vocab80/M758 untouched.

## Results — fresh M764 eval (264 pairs)
| Metric | Baseline M765 v2 | M807 v3 | 807-ok criterion | Result |
|---|---:|---:|---:|---|
| key_menu overall | 221/240 = 92.08% | **236/240 = 98.33%** | ≥228/240 (95%) | PASS |
| Tools | 21/40 = 52.5% | **40/40 = 100%** | ≥36/40 (90%) | PASS |
| File/Edit/Search/Settings | each 40/40 | each 40/40 | each ≥38/40 | PASS |
| View | 40/40 | **36/40 = 90%** | ≥38/40 (95%) | **FAIL** |
| Replace All | 4/4 | **4/4** | 4/4 | PASS |
| Find Next | 0/4 | **4/4 = 100%** | ≥3/4 | PASS |
| Close | 0/4 | **4/4 = 100%** | ≥3/4 | PASS |
| Find what: / Replace with: | 4/4 each | 4/4 each | ≥3/4 each | PASS |
| Replace (button) | 4/4 | **0/4 = 0%** | ≥3/4 | **FAIL** |
| replace_dialog overall | 16/24 = 66.67% | **20/24 = 83.33%** | ≥20/24 | PASS |
| params / train time | 188,588 / — | 188,588 / 220.5s | =188,588 / ≤5400s | PASS |

- **Verdict `807-partial`**: failed `other5_key_menus_each_ge_38of40` (View 36/40) and `fields_and_replace_each_ge_3of4` (Replace 0/4). All other prereg criteria met (after correcting a derived float-rounding bug in `replace_dialog_overall_ge_20of24`: 20/24 hits exactly meets ≥20/24; corrected derived criterion true, raw metrics/per_pair unchanged; `meta.postprocess_note` recorded; verdict remains partial due to View and Replace failures).
- **Confusion/failure analysis (honest)**: all 4 View failures are in `replace_dialog` state, predicted xy [1490,746] inside `Close` GT (confusion `Close: 4`) — Close overshoot/pos_weight caused View to be mispredicted as Close inside replace-dialog screens; View on all other states is 36/36. All 4 Replace failures predicted xy [1482,674] inside `Replace All` GT (confusion `Replace All: 4`) — Replace button confused with Replace All. Targeted training dramatically fixed Tools (21/40→40/40), Find Next (0/4→4/4), Close (0/4→4/4), and overall key menu (98.33%), but introduced/retained two confusions (Replace↔Replace All; Close stealing View in replace-dialog).
- Per-label details/failures/confusion and per_pair are in `m807_npp_crop_v3.json`; train loss 0.36949→0.01005 (100 epochs, 39,800 crops, 22,287 edge pads, 0 skipped).

## Honest boundaries
- NPP remains in-domain 7th open-source app targeted route, not held-out generalization; only specified menu/controls task; training uses existing M761/M696/M764 data only (0 new collection).
- New checkpoint `policy_gui_ground_m807_npp_v3.pt` is a `807-partial` asset (not canonical; old M765 v2 remains canonical and untouched). Per M806 prereg, M808 live as planned (requiring 807-ok) does **not** execute; next step must be a docs/offline component analysis/new route prereg (e.g., restricted live task on 807 checkpoint avoiding Replace button and View-in-dialog, or a new adjusted training config — not blind repeat).
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/v3.4/v3.5/v3.6/v3.7; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=5 (4→5), train_minutes_today=14.85 (11.17+220.5s/60=+3.68; cap 600), collect_sessions_today=4, live_sessions_today=16.

## Next move
- M808 docs/offline component analysis + next route prereg (0 train/0 collect/0 live/desktop untouched): evaluate restricted live task using 807 partial checkpoint (e.g., 6-step menu File→Edit→Search→View→Settings→Tools where View is evaluated only in non-replace_dialog states + ReplaceAll SendInput Unicode + predicted Close button dialog_closed; avoids Replace button and View-in-dialog confusion) vs adjusted training config to fix confusions; select one safe feasible lever with moves/expected_delta/stop_rule/criteria; preserve old M765 canonical and all boundaries.
