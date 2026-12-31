# M799 Results — NPP Replace All pure keyboard input (no clipboard paste) + clipboard read-only memory readback gate + screenshot-only localization (guarded live)

- Date: 2026-12-31
- Verdict: **partial (`799-partial`)** per `results/paper/M798_PREREG.md` criteria (not `799-ok`).
- Live session: 1 (start ~17:39:04 local; elapsed 125.1s; last_run 2026-12-31T17:15:57 → gap 23m07s ≥ 20min; 0 training / 0 collection).
- Evidence: `results/computer_use/m799_npp_replaceall_keyboard_readback_guarded.json`; script `experiments/computer_use/m799_npp_replaceall_keyboard_readback_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m799_scratch/`.
- Prereg: `results/paper/M798_PREREG.md`; prior prereg/script preflight M798/M799 commit `d1139c3`.

## Setup and safety
- Model: single frozen M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 0 training).
- App/session: own Notepad++ `-multiInst -nosession` + own scratch ASCII `m799_live_doc.txt` (3 lines CRLF `M770_OLD alpha` / `M770_OLD beta` / `keep M770 tail`; 2× `M770_OLD`; len 47; original sha256 `7f39230c...`; recreated per trial/deleted). Desktop probe `[2560, 1440]` OK; no existing user Notepad++ process; launched pids `[15724, 21420, 34976]`; no visible NPP; no non-own new windows; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp files removed.
- Clipboard safety: before touching, `clipboard_snapshot_all` enumerated 8 formats and stored data in memory only (metadata only; content never logged/written/printed); probe restore `restored=true`, `left_own_token=false`; per-field immediate restore after each attempt; per-trial final restore; `clipboard.all_restored=true`, `left_own_token_any=false`, `content_never_logged=true`; **`clipboard_paste_count=0`** (clipboard never used to paste input); **`uia_input_calls=0`**, `uia_control_addressing_calls=0`; clipboard restored and verified afterward.

## Protocol executed (guarded stop before Replace All)
Per prereg §2: `Ctrl+H` own Replace dialog (#32770 win32 window enum only) → stability gate → screenshot-only sliding raw_max 512×288 stride 128×96 cell 4px mask `[2,0,2558,1390]` → predict `Find what:` / `Replace with:` / `Replace All` → click predicted field center → Ctrl+A → pure keyboard type token up to 2 attempts (`pyautogui.write(token, interval=0.05)` as `keyboard:write`; then explicit Shift map uppercase/`_` as `keyboard:explicit_shift`) → Ctrl+A Ctrl+C → in-memory compare against token (length only recorded) → immediately restore original clipboard all formats and verify. Per prereg, any field readback failure must **not** click Replace All; script safe-closed dialog, so no forward/reverse disk action occurred (after-kill disk exact 3/3).

## Results (3 trials)
- Predictions: `Find what:` 6/6 in_gt (pred [1102,614], logit 0.1606, rank1, margin0, infer 0.39–0.61s); `Replace with:` 6/6 in_gt (pred [1102,642], logit 0.042, rank1, margin0, infer 0.38–0.40s); `Replace All` 6/6 in_gt (pred [1494,674] in GT [1419,660,137,23], logit 2.9886, rank1, margin0, infer 0.37–0.42s); all in_client.
- Per trial: 43 steps; 40.68s / 40.52s / 40.53s; forward_ok 0/3; reverse_ok 0/3; after-kill exact original 3/3; `success` 0/3; `trial_full_success` 0/3.
- Input readback: **all 12 field attempts failed readback** (`readback_len=326` constant vs expected len 8). Each field tried both `keyboard:write` then `keyboard:explicit_shift`; both attempts failed in all 12 fields. Therefore the readback gate blocked Replace All clicks (as designed) and forward/reverse disk verification stayed 0/3.
- Failure criteria: `trials_full_success_ge_2=false`, `forward_disk_ok_ge_2=false`, `reverse_disk_ok_ge_2=false`, `input_readback_fields_12_all_ok=false`; all other criteria true (predictions 6/6 each, input_method_all_keyboard true, clipboard_paste_count_zero true, no UIA calls, clipboard restored all, cleanup/guard0/nonown0/errors[]).
- Timing: total 125.1s; 1 live session; 0 training / 0 collection.

## Failure analysis and component finding (honest)
- The constant `readback_len=326` across all 12 fields/trials/phases is **not** the typed token (len 8) and is identical every time. That strongly indicates `Ctrl+C` in the NPP Replace dialog did **not** copy the field content, leaving the original (restored) clipboard unchanged (metadata length only; content never inspected/logged).
- Consequently the M799 readback gate was invalid for this dialog: it tested the clipboard, not the field. We cannot claim whether pure keyboard typing landed correctly, because the gate blocked before Replace All and disk verification; no forward/reverse disk success is claimed.
- **M796 caveat discovered (honest correction of interpretation)**: M796 used `clipboard_set_text(token)` then `Ctrl+V` then `Ctrl+A Ctrl+C` and compared clipboard to token. If `Ctrl+C` in the Replace dialog is a no-op, that readback would trivially equal the token from the paste clipboard rather than reading the field. M796's disk forward/reverse/after-kill exact 3/3 remains valid evidence that clipboard paste inserted the token and the loop worked, but its `12/12 field readback` should be interpreted as clipboard-state check, not independent field-content proof. Raw M796 JSON/verdict remain unchanged; this caveat is recorded for honest accounting.
- Per M798_PREREG and §5: `799-partial` → no claim of pure keyboard path; change route/component analysis before any repeat (not a blind rerun). Keyboard-input route now has 2 unsuccessful attempts (M771 partial with per-char type_ascii; M799 partial with invalid Ctrl+C readback gate).

## Honest boundaries
- NPP remains the in-domain 7th open-source app targeted route, not held-out generalization; only Replace All task (forward/reverse phases), not all NPP controls/general GUI; offline weak spots Tools 52.5% / Find Next 0/4 / Close 0/4 remain.
- M799 used keyboard events (not pixel typing/not OS-level pure screenshot end-to-end); clipboard was still used read-only for readback (not fully clipboard-free), though `clipboard_paste_count=0`; M799 is partial and provides no new capability claim.
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 all <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/v3.4/v3.5/v3.6/v3.7; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=4, train_minutes_today=11.17 (cap 600), collect_sessions_today=4, live_sessions_today=13 (M799 adds 1 live).

## Next move
- M800 docs/offline prereg (0 train/0 collect/0 live/desktop untouched): component-analysis route change removing the invalid Ctrl+C readback gate; prereg NPP Replace All pure keyboard input + disk-semantic verifier as sole post-input verifier on own scratch doc (per-phase fresh original file, safe close/no blind click when pred not in GT/client, key strategies pyautogui.write / explicit Shift, optional post-failure revert own scratch file), with staged `800-ok` / partial criteria and boundaries; then live only after new prereg and anti-jitter.
