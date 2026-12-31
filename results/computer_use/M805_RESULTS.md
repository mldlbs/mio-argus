# M805 Results — NPP 5-step reversible menu sequence + SendInput Unicode pure keyboard Replace All reversible disk closed loop combined chain (NO clipboard use at all, NO UIA, NO readback gate; guarded live)

- Date: 2026-12-31
- Verdict: **`805-ok`** (all 28 prereg criteria true; per `results/paper/M804_PREREG.md`).
- Live session: 1 (start ~20:11:38 local; elapsed 145.6s; last_run 2026-12-31T19:41:05 → gap ~30m33s ≥ 20min; 0 training / 0 collection).
- Evidence: `results/computer_use/m805_npp_5step_sendinput_replaceall_chain_guarded.json`; script `experiments/computer_use/m805_npp_5step_sendinput_replaceall_chain_guarded.py`; screens `artifacts/computer_use/m5v/noncanvas_m672/m805_scratch/`.
- Prereg: `results/paper/M804_PREREG.md`.

## Setup and safety
- Model: single frozen M765 recipe v2 checkpoint `policy_gui_ground_m765_npp_v2.pt` (V_task=12, `GuiGroundV5(12)`=188,588 params ≤10⁸; split=fresh; 0 training).
- App/session: own Notepad++ `-multiInst -nosession` + own scratch ASCII `m805_live_doc.txt` (3 lines CRLF `M770_OLD alpha` / `M770_OLD beta` / `keep M770 tail`; 2× `M770_OLD`; len 47; original sha256 `7f39230c...`; recreated per trial/deleted; failure restore path available/not needed). Desktop probe `[2560, 1440]` OK; no existing user Notepad++ process; launched pids `[27396, 13464, 4140]`; no visible NPP; no non-own new windows; `guard_violations=0`; `nonown_new_windows_total=0`; `errors=[]`; `cleanup_ok=true`; temp files removed.
- **No clipboard use at all**: zero clipboard API calls, zero Ctrl+C/Ctrl+V, zero reads/writes/logging (`clipboard_touched=false`, `clipboard_paste_count=0`, `clipboard_copy_count=0`, `clipboard_api_calls=0`, `clipboard_content_never_logged=true`, `inputs_clipboard_untouched=true`).
- **No UIA Edit/ValuePattern/UIA control addressing** (`uia_input_calls=0`, `uia_control_addressing_calls=0`); **no Ctrl+C readback gate**; disk semantic verifier is sole post-input verifier.
- Input injection: `keyboard:sendinput_unicode` via ctypes `user32.SendInput`; per char `INPUT` type=1, `KEYBDINPUT` `wVk=0`, `wScan=ord(ch)`, `dwFlags=KEYEVENTF_UNICODE` 0x0004 keydown + 0x0006 keyup; sleep 0.05s; bypasses layout/Shift/IME.

## Protocol executed (same own NPP/doc per trial)
- Part 1 (5-step reversible menu sequence, screenshot-only): `File → Edit → Search → View → Settings`; each step baseline stability gate → sliding raw_max 512×288 stride 128×96 cell 4px mask `[2,0,2558,1390]` predict menu label (GT File[0,23,33,19]/Edit[33,23,36,19]/Search[69,23,53,19]/View[122,23,41,19]/Settings[302,23,60,19]) → click predicted center if in GT/client → 1.2s verify menu_opened → Esc → restore loop ≤3 (pd_restore<0.05) → next step.
- Part 2 (Replace All reversible disk closed loop, SendInput Unicode): `Ctrl+H` #32770 → stability gate → screenshot-only predict `Find what:`/`Replace with:`/`Replace All` (GT [1086,602,226,21]/[1086,631,255,21]/[1419,660,137,23]) → click predicted Find field center → 0.3s → Ctrl+A → 0.12s → SendInput Unicode `M770_OLD` → 0.3s → Replace field same `M770_NEW` → click predicted Replace All → 1.0s → msgbox safe Enter/WM_CLOSE (detected=false normal) → close dialog → main foreground → Ctrl+S → 0.7s → disk verify forward exact expected_forward → reverse Ctrl+H Find=`M770_NEW`/Replace=`M770_OLD` → disk verify exact original → own kill_tree → after-kill exact original → temp delete.

## Results (3 trials, all full chain success)
- Per trial: 72 steps; 47.65s / 47.32s / 47.34s; total 145.6s; **combined chain success 3/3**; menu_strict_all 3/3; forward_ok 3/3; reverse_ok 3/3; after_kill_ok 3/3.
- Menu sequence: **step strict 15/15**; **restored 15/15** (restore_attempts all 1); **pred_in_client 15/15**; **menu_opened 15/15**; predictions File [18,34], Edit [50,38], Search [102,34], View [146,38], Settings [330,34] all in_gt/in_client; pd_restore range 0.00165–0.00540 (<0.05); in_gt 15/15.
- Replace All: forward exact expected_forward 3/3 (`new_count=2`, `old_count=0`, len 47, sha256 `9e78d289421ca66cafb3ea57ee3ef2be74f5a1230313c4f39086477cf50e16c8`); reverse exact original 3/3 byte-equal (`old_count=2`, `new_count=0`, sha256 `7f39230cb07aeee571bf0722b10640836fd80130526c63ebbea73dfc0afa57b1`); after-kill exact original 3/3.
- Replace All predictions: Replace All **6/6 in_gt** ([1494,674] in GT [1419,660,137,23]); Find what: **6/6 in_gt** (forward [1102,614], reverse [1158,614]); Replace with: **6/6 in_gt** (forward [1102,642], reverse [1162,642]); all in_client, rank1 margin0.
- Inputs: 12/12 executed fields `input_method="keyboard:sendinput_unicode"`, `typed_len=8`, `sendinput_chars_sent=8`, `sendinput_units=16`, `clipboard_used=false`, `clipboard_paste_used=false`, `uia_used=false`.
- 0 training / 0 collection; 1 live session; total elapsed 145.6s.
- **Postprocess note (honest)**: script OUT initially wrote `m805_npp_5step_replaceall_chain_guarded.json`; fixed script OUT to canonical `m805_npp_5step_sendinput_replaceall_chain_guarded.json` and renamed JSON file; raw trial metrics/predictions/disk hashes/inputs unchanged; `meta.postprocess_note` records this.

## Honest boundaries
- NPP remains the in-domain 7th open-source app targeted route, not held-out generalization; only specified menu sequence and Replace All task, not all NPP controls/general GUI; offline weak spots Tools 52.5% / Find Next 0/4 / Close 0/4 remain.
- Input is synthetic Unicode keyboard events via Windows SendInput (not physical keyboard, not pixel typing, not OS-level pure screenshot end-to-end); menu steps use screenshot-only predicted click + Esc/restore, not keyboard menu navigation; no pre-click field content readback (disk semantic verifier sole post-input verifier); clipboard completely untouched (0 APIs); no UIA input/control addressing.
- What this adds: same-session multi-skill chain combining 5-step reversible menu grounding/restoration (15/15 strict/restored/pred_in_client/opened) with pure SendInput Unicode zero-clipboard Replace All reversible disk loop (3/3 full chain) using single frozen 188,588-param policy; M803 single-task 803-ok, M788 menu 788-ok, M793 UIA-input chain 793-ok preserved.
- Firefox route remains closed (M783 49/84, M786 56/84, M791 ensemble 62/84 all <80%; no Firefox live; negative assets preserved; not added to app count).
- Prior results/boundaries preserved: M758/M768/M765/M767/M771 partial/M773/M776/M779/M780/M782/M783/M785/M786/M788/M791/M793/M796/M799/M801/M803/v3.4/v3.5/v3.6/v3.7; 10¹⁰ offline parity untested boundary unchanged; broad H' unproven; screenshot-only general GUI unsolved; infer timing report only (no 1/100 live latency claim); not rerun Qwen (8B≠10¹⁰).
- Budget 2026-12-31: train_runs_today=4, train_minutes_today=11.17 (cap 600), collect_sessions_today=4, live_sessions_today=16 (M805 adds 1 live).

## Next move
- M806 docs/offline §9.1 next-lever evaluation/prereg (0 train/0 collect/0 live/desktop untouched): optional capstone v3.8 addendum consolidation (M802–M805), and extend beyond NPP in-domain single-app route: evaluate new task/feedback dimension or app feasibility per M775/read-only risk; select safe feasible lever with moves/expected_delta/stop_rule/criteria; preserve all boundaries.
