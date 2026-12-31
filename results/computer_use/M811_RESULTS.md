# M811 Results — Notepad++ recipe v4 symmetric targeted offline training + fresh M764 offline eval (0 collection / 0 live / desktop untouched)

- Date: 2026-12-31
- Verdict: **`811-partial`** per `results/paper/M810_PREREG.md` criteria (not `811-ok`; only Replace button criterion failed).
- Run: 1 offline train run (start ~23:10:45 local; elapsed 448.6s; train 286.5s, eval 147.6s; last_run 2026-12-31T22:41:22 → gap 29m23s ≥20min; 0 collection / 0 live / desktop untouched).
- Evidence: `results/computer_use/m811_npp_crop_v4.json`; script `experiments/computer_use/m811_npp_expert_v4_symmetric.py`; new checkpoint `artifacts/computer_use/m5v/phase1_screenshot_target_v1/policy_gui_ground_m811_npp_v4.pt` (759,973 bytes, sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`).
- Old canonical `policy_gui_ground_m765_npp_v2.pt` (759,781 bytes) and M807 `policy_gui_ground_m807_npp_v3.pt` (759,973 bytes) untouched; new checkpoint kept as partial/negative asset.

## Setup (fixed prereg config; no eval selection)
- Data (existing only, 0 new collection): train M761 40 + M696 NPP 4 = 44 screens / 288 rows; eval-only fresh M764 40 screens / 264 pairs (240 key menu + 24 replace dialog: Tools 40, Replace All 4, Find Next 4, Close 4, Replace 4, Find what:/Replace with: 4 each; no path/sha overlap).
- Model: `GuiGroundV5(12)` = **188,588 params ≤10⁸**; seed 0; split=fresh.
- Fixed symmetric config: epochs 100; batch 32; Adam lr 1e-3; mild aug/edge pad≤64/BCE same; **all 6 replace-dialog labels + Tools oversampled ≥40 rows/label/epoch** (other 5 key menus ≥15; fresh epoch 498 crops, extra 210; replace crops 6×40=240, Close+FindNext share 33% vs M807 57%); per-sample pos_weight 25 for Find Next/Close/Replace else 20; max_train_ann_per_ep 2000; single fresh eval after 100 epochs.
- Safety/budget: 1 train run; 0 collection/0 live/desktop untouched; only new checkpoint/output written; old M765/M807/old results/vocab80/M758 untouched; dry-check passed.

## Results — fresh M764 eval (264 pairs)
| Metric | Baseline M765 v2 | M807 v3 | M811 v4 | 811-ok criterion | Result |
|---|---:|---:|---:|---:|---|
| key_menu overall | 221/240 = 92.08% | 236/240 = 98.33% | **240/240 = 100%** | ≥228/240 (95%) | PASS |
| Tools | 21/40 = 52.5% | 40/40 = 100% | **40/40 = 100%** | ≥36/40 (90%) | PASS |
| File/Edit/Search/Settings | each 40/40 | each 40/40 | **each 40/40** | each ≥38/40 | PASS |
| View | 40/40 | 36/40 = 90% | **40/40 = 100%** (recovered) | ≥38/40 (95%) | PASS |
| Replace All | 4/4 | 4/4 | **4/4** | 4/4 | PASS |
| Find Next | 0/4 | 4/4 | **4/4 = 100%** | ≥3/4 | PASS |
| Close | 0/4 | 4/4 | **4/4 = 100%** | ≥3/4 | PASS |
| Find what: / Replace with: | 4/4 each | 4/4 each | **4/4 each** | ≥3/4 each | PASS |
| Replace (button) | 4/4 | 0/4 | **0/4 = 0%** | ≥3/4 | **FAIL** |
| replace_dialog overall | 16/24 = 66.67% | 20/24 = 83.33% | **20/24 = 83.33%** | ≥20/24 | PASS |
| params / train time | 188,588 / — | 188,588 / 220.5s | 188,588 / 286.5s | =188,588 / ≤5400s | PASS |

- **Verdict `811-partial`**: only `fields_and_replace_each_ge_3of4` failed (Replace button 0/4). All other criteria met: key_menu 240/240 perfect (all 6 menu labels including Tools/View 40/40), Replace All 4/4, Find Next 4/4, Close 4/4, Find what:/Replace with: 4/4, replace_dialog 20/24 (83.33%).
- **Confusion/failure analysis (honest)**: all 4 Replace failures predicted xy [1482,674] inside `Replace All` GT [1419,660,137,23] (confusion Replace All:4; rank median 2.0, margin -1.1012) — Replace button (GT [1419,631,137,23]) remains confused with Replace All even with symmetric oversampling 40 + pos_weight 25; likely visual/context ambiguity in the small model. Symmetric config successfully recovered View 40/40 (Close dominance fixed: 36→40) and kept Tools/Find Next/Close/ReplaceAll/fields at 100%/4-of-4, and pushed key_menu to 240/240.
- Loss 0.33052→0.01153 (100 epochs, 49,800 crops, 22,192 edge pads, 0 skipped).

## Honest boundaries
- NPP remains in-domain 7th open-source app targeted route, not held-out generalization; only specified menu/controls task; training uses existing M761/M696/M764 data only (0 new collection).
- New checkpoint `policy_gui_ground_m811_npp_v4.pt` is an `811-partial` asset (Replace button still 0/4); old M765 v2 remains canonical, M807 partial asset untouched. Per M810 prereg, M812 live as planned (requiring 811-ok full criteria) does not execute; next docs/offline step decides restricted live route (e.g., M811 checkpoint 6-step menu + Find Next + ReplaceAll + Close avoiding Replace button; all used controls offline 100%/4-of-4) or another lever — no blind repeat.
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/v3.4/v3.5/v3.6/v3.7/v3.8; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=6 (5→6), train_minutes_today=19.63 (14.85+286.5s/60=+4.78; cap 600), collect_sessions_today=4, live_sessions_today=17.

## Next move
- M812 docs/offline component analysis + next route prereg (0 train/0 collect/0 live/desktop untouched): evaluate restricted live using M811 checkpoint (6-step menu + predicted Find Next click dialog-alive + SendInput Unicode ReplaceAll reversible disk loop + predicted Close dialog_closed; avoids Replace button; every used control offline 100%/4-of-4) vs other lever (capstone v3.9 / new task); select one safe feasible lever with moves/expected_delta/stop_rule/criteria; preserve old M765 canonical, M807/M811 partial assets and all boundaries.
