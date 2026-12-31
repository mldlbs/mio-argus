# M813 Results — restricted live using M811 partial checkpoint: 6-step menu incl Tools + predicted Find Next click + SendInput Unicode ReplaceAll + predicted Close (guarded live)

- Date: 2027-01-01
- Verdict: **`813-partial`** per `results/paper/M812_PREREG.md` criteria (not `813-ok`).
- Live session: 1 (start ~00:11:12 local; elapsed 133.6s; last_run 2026-12-31T23:40:55 → gap ~30m17s ≥20min; 0 training / 0 collection; new day 2027-01-01).
- Evidence: `results/computer_use/m813_npp_6step_findnext_sendinput_replaceall_close_guarded.json`; script `experiments/computer_use/m813_npp_6step_findnext_sendinput_replaceall_close_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m813_scratch/`.
- Prereg: `results/paper/M812_PREREG.md`.

## Setup and safety
- Model: M811 partial checkpoint `policy_gui_ground_m811_npp_v4.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 759,973 bytes sha256 `319f24fee2facf170c6dcb6af06bdd7911b4d42655bf77865fe93c4664bb5616`; dry-run + live verified filename/sha256; NOT retroactively `811-ok`/`807-ok`). Old canonical M765 v2 and M807 v3 untouched.
- App/session: own Notepad++ `-multiInst -nosession` + own scratch ASCII `m813_live_doc.txt` (3 lines CRLF `M770_OLD alpha` / `M770_OLD beta` / `keep M770 tail`; 2× `M770_OLD`; len47; original sha256 `7f39230c...`; recreated per trial/deleted; failure restore path available/not needed). Desktop probe `[2560, 1440]` OK; no existing user NPP; launched pids `[27632, 17840, 14164]`; no visible NPP; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp removed.
- **No clipboard use at all**: zero clipboard API calls, zero Ctrl+C/Ctrl+V, zero reads/writes/logging (`clipboard_touched=false`, `clipboard_paste_count=0`, `clipboard_copy_count=0`, `clipboard_api_calls=0`, `clipboard_content_never_logged=true`, `inputs_clipboard_untouched=true`); `uia_input_calls=0`; no Ctrl+C readback gate; input `keyboard:sendinput_unicode` (ctypes SendInput KEYEVENTF_UNICODE).

## Protocol executed
Per M812_PREREG §2: Part 1 6-step menu `File→Edit→Search→View→Settings→Tools` (screenshot-only) → Part 2 `Ctrl+H` #32770 → predict Find what:/Replace with:/Replace All → click predicted Find field center → Ctrl+A → SendInput Unicode `M770_OLD` → Replace field same `M770_NEW` → screenshot still-open dialog → **predict Find Next (GT [1419,602,137,23])** → only click if pred in GT/in_client → verify dialog alive → click Replace All → msgbox safe → predict/click Close → verify dialog_closed → Ctrl+S → disk verify; reverse similarly.

## Results (3 trials)
- Per trial: 64 steps; 44.29s / 43.01s / 42.99s; total 133.6s; forward_ok 0/3; reverse skipped 3/3 (`reverse_skipped=true`, `reverse_attempted=false`); after-kill exact original 3/3; combined chain 0/3.
- Menu: **step strict 18/18; restored 18/18; pred_in_client 18/18; menu_opened 18/18**; each label File/Edit/Search/View/Settings/Tools **3/3 in_gt/in_client**; preds File [18,34], Edit [50,34], Search [94,34], View [142,34], Settings [330,34], Tools [386,34]; pd_restore 0.00096–0.00485 (<0.05); restore_attempts all 1.
- Replace dialog predictions: Find what: 3/3 in_gt ([1102,614] logit -0.1053 rank1); Replace with: 3/3 in_gt ([1102,642] logit 0.0595 rank1); Replace All 3/3 in_gt ([1490,674] logit 2.9125 rank1); **Find Next 0/3 in_gt** — pred **`[1126,646]`** (inside Replace with field area), logit 4.7855, while GT best was `[1490,614]` logit 4.4913 (gt_rank_masked 2, margin -0.2943, topk3 True); identical all 3 trials. Because pred not in GT/client, per prereg no blind click: Find Next not clicked; `find_next_pred_not_in_gt` failure recorded; safe helper closed dialog; **Replace All and Close were never clicked** (no disk loop claim; forward disk 0/3; reverse skipped; after-kill original 3/3).
- Inputs: 6/6 executed fields in forward phases `keyboard:sendinput_unicode` typed_len 8 ok; 0 clipboard APIs; 0 UIA calls.
- Total elapsed 133.6s; 1 live session; 0 training / 0 collection.

## Failure analysis (honest)
- **M811 offline eval Find Next 4/4** was measured on M764 replace_dialog screens (empty Find/Replace fields); in live after filling Find what=`M770_OLD` and Replace with=`M770_NEW` via SendInput Unicode, the dialog pixels changed and the model's top1 for Find Next shifted to [1126,646] (Replace with field area, logit 4.7856) slightly above the true Find Next peak [1490,614] (logit 4.4913; rank2 margin -0.2943). This is a live distribution shift between offline empty-field dialog state and live typed-field dialog state for the Find Next label.
- Because the Find Next gate blocked Replace All/Close clicks, no ReplaceAll/Close/disk success claim; safety/cleanup/clipboard/no-UIA protocol still clean (guard0/nonown0/errors[]/clipboard untouched/after-kill exact original 3/3). M813 is `813-partial`; per prereg no blind repeat; next docs/offline step should component-analyze/re-route (e.g., omit Find Next or predict before typing fields; or accept M811 restricted live without Find Next; or capstone v3.9).
- **Postprocess note**: script OUT initially wrote `m813_npp_6step_sendinput_replaceall_close_guarded.json`; fixed script OUT to canonical `m813_npp_6step_findnext_sendinput_replaceall_close_guarded.json` and renamed JSON file; raw trial evidence/metrics/predictions/disk hashes unchanged (`meta.postprocess_note` recorded).

## Honest boundaries
- NPP remains in-domain 7th open-source app targeted route, not held-out generalization; only specified 6-step menu+FindNext+ReplaceAll+Close task; **M811/M807 checkpoints remain partial** (not retroactively 811-ok/807-ok; old M765 canonical untouched); Find Next semantic verification was only planned as pred in_gt/clicked/dialog alive/loop continue (no clipboard/UIA/OCR independent selection verification), and in this run Find Next was never clicked.
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/M805/M807/M809/M811/v3.4/v3.5/v3.6/v3.7/v3.8; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2027-01-01 (new day reset): train_runs_today=0, train_minutes_today=0.0 (cap600), collect_sessions_today=0, live_sessions_today=1 (M813 adds 1 live; prior day 2026-12-31 closed at train 6/19.63min, collect 4, live 17).

## Next move
- M814 docs/offline component analysis + next route prereg (0 train/0 collect/0 live/desktop untouched): evaluate restricted live using M811 checkpoint WITHOUT Find Next (or Find Next predicted before typing fields on empty dialog matching offline eval) + 6-step menu + ReplaceAll + Close (all used controls offline 100%/4-of-4); or capstone v3.9 consolidation; select safe feasible lever with moves/expected_delta/stop_rule/criteria; preserve old M765 canonical, M807/M811 partial assets and all boundaries.
