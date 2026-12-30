"""M755: targeted SumatraPDF `打印` toolbar data collection (collection-only).

Launches own maximized SumatraPDF windows with own minimal temporary PDFs; captures
new 2560x1440 screenshots + UIA GT annotations across varied document/UI states.
0 training, 0 live 23-target eval. Own processes/temp PDFs only; never touches
existing user windows/docs/credentials; no explorer/GIMP/QGIS operations.
Prereg: results/paper/M755_PREREG.md
Output: results/computer_use/m755_sumatra_toolbar_dataset.json
Screens: artifacts/computer_use/m5v/noncanvas_m672/m755_capture/
"""
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import psutil  # noqa: E402
import pyautogui  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402
import m687_crop_v5_capacity_aug as M687  # noqa: E402
import m703_noncanvas_live_newapps as M703  # noqa: E402

OUT = ROOT / "results/computer_use/m755_sumatra_toolbar_dataset.json"
CAPTURE = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m755_capture"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672/m755_scratch"
W0, H0 = 2560, 1440
APP = "sumatrapdf"
N_DOCS = 12
PRINT_GT_EXPECTED = [30, 26, 28, 26]


def make_pdf(label, n_pages=1, landscape=False):
    """Own minimal multi-page PDF; ASCII-only unique labels; no external data."""
    w, h = (792, 612) if landscape else (612, 792)
    media = f"[0 0 {w} {h}]"
    y = 700 if not landscape else 520
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>"]
    page_obj_start = 3
    content_obj_start = page_obj_start + n_pages
    font_obj = content_obj_start + n_pages
    kids = " ".join(f"{page_obj_start+i} 0 R" for i in range(n_pages))
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode())
    streams = []
    for i in range(n_pages):
        tx = f"{label} page {i+1} of {n_pages}"
        s = f"BT /F1 20 Tf 60 {y} Td ({tx}) Tj ET".encode("latin-1", errors="ignore")
        streams.append(s)
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox {media} /Contents {content_obj_start+i} 0 R "
                    f"/Resources << /Font << /F1 {font_obj} 0 R >> >> >>".encode())
    for s in streams:
        objs.append(b"<< /Length " + str(len(s)).encode() + b" >>\nstream\n" + s + b"\nendstream")
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, ob in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + ob + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n".encode() + b"0000000000 65535 f \n"
    for off in offsets[1:]:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def visible_windows():
    out = {}

    def cb(h, _):
        try:
            if win32gui.IsWindowVisible(h):
                t = (win32gui.GetWindowText(h) or "").strip()
                c = win32gui.GetClassName(h) or ""
                _, pid = win32process.GetWindowThreadProcessId(h)
                out[h] = {"title": t, "class": c, "pid": pid}
        except Exception:
            pass
        return True

    win32gui.EnumWindows(cb, None)
    return out


def ensure_fg_retry(h, tries=3, sleep_s=0.5):
    for i in range(tries):
        try:
            if M703.ensure_fg(h):
                return True, i + 1
        except Exception:
            pass
        time.sleep(sleep_s)
    return False, tries


def annotate_hwnds(state, hwnds):
    anns, seen = [], set()
    for h in hwnds:
        try:
            cands, _, _ = M247.capture_uia(M.wrap(h))
        except Exception:
            continue
        for c in cands:
            t = (c.get("text") or "").strip()
            if not t or not bool(c.get("enabled", True)):
                continue
            x, y, w, hh = [int(v) for v in (c.get("rect") or [0, 0, 0, 0])]
            if w < 4 or hh < 4 or x < -2 or y < -2 or x + w > W0 + 2 or y + hh > H0 + 2:
                continue
            x0, y0, x1, y1 = max(0, x), max(0, y), min(W0, x + w), min(H0, y + hh)
            if x1 <= x0 or y1 <= y0:
                continue
            key = (t, c.get("control_type") or "", (x0, y0, x1 - x0, y1 - y0))
            if key in seen:
                continue
            seen.add(key)
            anns.append({"app": APP, "state": state, "text": t,
                         "role": c.get("control_type") or c.get("cls") or "",
                         "rect": [x0, y0, x1 - x0, y1 - y0], "enabled": True})
    return anns


def add_state(screens, doc_idx, state_name, hwnds, extra=None):
    if isinstance(hwnds, int):
        hwnds = [hwnds]
    CAPTURE.mkdir(parents=True, exist_ok=True)
    shot = pyautogui.screenshot().convert("RGB")
    if shot.size != (W0, H0):
        print(f"[state] skip {state_name} doc={doc_idx}: size={shot.size}", flush=True)
        return None
    path = CAPTURE / f"m755_sumatrapdf_doc{doc_idx:02d}_{state_name}.png"
    shot.save(path)
    anns = annotate_hwnds(state_name, hwnds)
    rec = {"app": APP, "doc": doc_idx, "state": state_name,
           "screenshot": str(path.relative_to(ROOT)).replace("\\", "/"),
           "width": shot.width, "height": shot.height,
           "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "n_controls": len(anns), "annotations": anns}
    if extra:
        rec.update(extra)
    screens.append(rec)
    n_print = sum(1 for a in anns if M687.norm_label(a["text"]) == "打印")
    print(f"[state] doc{doc_idx:02d} {state_name}: controls={len(anns)} print_gt={n_print}", flush=True)
    return rec


def main():
    t_all = time.time()
    CAPTURE.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    # desktop probe first
    try:
        probe = pyautogui.screenshot()
        print(f"[desktop] OK size={probe.size}", flush=True)
    except Exception as e:
        res = {"status": "desktop_unavailable", "error": repr(e), "verdict": "partial",
               "meta": {"note": "M755 desktop unavailable; no app launched/no capture", "seconds": round(time.time() - t_all, 1)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[desktop] unavailable; abort", flush=True)
        return

    # do not touch any existing user SumatraPDF process/window
    existing = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            if "sumatrapdf" in (p.info.get("name") or "").lower():
                existing.append({"pid": p.info.get("pid"), "name": p.info.get("name")})
        except Exception:
            pass
    if existing:
        res = {"status": "existing_sumatrapdf_process", "existing": existing, "verdict": "partial",
               "meta": {"note": "M755 abort: existing SumatraPDF process present; never touch user process",
                        "seconds": round(time.time() - t_all, 1)}}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[abort] existing SumatraPDF process", existing, flush=True)
        return

    before_wins = visible_windows()
    screens = []
    errors = []
    skipped = []
    launched_pids = []
    temp_pdfs_removed = 0

    for di in range(1, N_DOCS + 1):
        proc = None
        pdf_path = SCRATCH / f"m755_doc{di:02d}.pdf"
        try:
            n_pages = 1 + (di % 4)  # 1..4 pages cycling
            landscape = (di % 3 == 0)
            label = f"M755 Sumatra capture doc {di:02d}"
            pdf_path.write_bytes(make_pdf(label, n_pages=n_pages, landscape=landscape))
            proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(pdf_path)])
            launched_pids.append(proc.pid)
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
            if hwnd is None:
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if "sumatra" in (ot or "").lower() or "m755" in (ot or "").lower():
                        hwnd = (oh, ot, oc)
                        break
            if hwnd is None:
                errors.append({"doc": di, "error": "window_not_found"})
                continue
            h, title, cls = hwnd
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.6)
            except Exception:
                pass
            ok_fg, fg_tries = ensure_fg_retry(h, tries=3, sleep_s=0.5)
            if not ok_fg:
                errors.append({"doc": di, "error": "window_not_foreground", "fg_tries": fg_tries})
                continue
            time.sleep(0.8)
            try:
                pyautogui.moveTo(1280, 720)
                time.sleep(0.35)
            except Exception:
                pass
            if win32gui.GetForegroundWindow() != h:
                errors.append({"doc": di, "error": "foreground_changed_before_main"})
                continue
            extra = {"title": title, "class": cls, "foreground_tries": fg_tries, "pages": n_pages,
                     "landscape": landscape, "client_rect": None}
            try:
                extra["client_rect"] = list(M736_client_rect(h))
            except Exception:
                pass
            add_state(screens, di, "main", [h], extra)

            # find bar (safe keyboard shortcut inside own foreground window)
            if win32gui.GetForegroundWindow() == h:
                pyautogui.hotkey("ctrl", "f")
                time.sleep(0.8)
                if win32gui.GetForegroundWindow() == h:
                    add_state(screens, di, "find_bar", [h], extra)
                else:
                    skipped.append({"doc": di, "state": "find_bar", "reason": "foreground_changed"})
                pyautogui.press("esc")
                time.sleep(0.4)
            else:
                skipped.append({"doc": di, "state": "find_bar", "reason": "not_foreground"})

            # goto page (safe keyboard shortcut; own dialog if any included in annotations)
            if win32gui.GetForegroundWindow() == h:
                pyautogui.hotkey("ctrl", "g")
                time.sleep(0.8)
                own_wins = [h]
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if oh != h and win32gui.IsWindowVisible(oh):
                        own_wins.append(oh)
                fg = win32gui.GetForegroundWindow()
                if fg in own_wins:
                    add_state(screens, di, "goto_page", own_wins, extra)
                else:
                    skipped.append({"doc": di, "state": "goto_page", "reason": "foreground_not_own"})
                pyautogui.press("esc")
                time.sleep(0.4)
                # close any own still-open extra window only (never non-own)
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if oh != h and win32gui.IsWindowVisible(oh):
                        try:
                            win32gui.PostMessage(oh, win32con.WM_CLOSE, 0, 0)
                        except Exception:
                            pass
                time.sleep(0.3)
            else:
                skipped.append({"doc": di, "state": "goto_page", "reason": "not_foreground"})
        except Exception as e:
            errors.append({"doc": di, "error": repr(e)})
            print("[doc err]", di, repr(e), flush=True)
        finally:
            if proc is not None:
                try:
                    killed = M.kill_tree(proc.pid)
                except Exception:
                    killed = []
                time.sleep(0.35)
            try:
                pdf_path.unlink(missing_ok=True)
                temp_pdfs_removed += 1
            except Exception:
                pass
        if errors and len(errors) >= 4:
            print("[stop] too many doc errors", errors[-2:], flush=True)
            break

    # cleanup check + non-own window guard
    after_wins = visible_windows()
    launched_set = set(launched_pids)
    new_wins = []
    nonown_new = []
    own_new = []
    for h, info in after_wins.items():
        if h in before_wins:
            continue
        new_wins.append({"hwnd": h, **info})
        if info.get("pid") in launched_set:
            own_new.append({"hwnd": h, **info})
        else:
            nonown_new.append({"hwnd": h, **info})
    # verify no launched process remains alive
    alive = []
    for pid in launched_pids:
        try:
            if psutil.pid_exists(pid):
                alive.append(pid)
        except Exception:
            pass
    cleanup_ok = bool(len(own_new) == 0 and len(alive) == 0)

    all_anns = [(s["doc"], s["state"], a) for s in screens for a in s["annotations"]]
    print_rows = [(d, st, a) for d, st, a in all_anns if M687.norm_label(a["text"]) == "打印"]
    print_screens = [s for s in screens if any(M687.norm_label(a["text"]) == "打印" for a in s["annotations"])]
    hashes = {s["sha256"] for s in screens}
    sizes_ok = all(s["width"] == W0 and s["height"] == H0 for s in screens)
    stats = {
        "n_screenshots": len(screens),
        "n_unique_sha256": len(hashes),
        "n_screens_with_print_gt": len(print_screens),
        "n_annotations": len(all_anns),
        "n_print_gt_boxes": len(print_rows),
        "annotation_rows_by_state": dict(Counter(st for _, st, _ in all_anns)),
        "screenshots_by_state": dict(Counter(s["state"] for s in screens)),
        "print_gt_rect_counts": dict(Counter(str(tuple(a["rect"])) for _, _, a in print_rows)),
        "print_gt_expected_rect": PRINT_GT_EXPECTED,
        "all_screens_2560x1440": bool(sizes_ok),
        "errors": errors,
        "skipped_states": skipped,
        "cleanup": {
            "own_processes_only": True,
            "launched_pids": launched_pids,
            "temp_pdfs_removed": temp_pdfs_removed,
            "alive_launched_pids_after": alive,
            "own_new_windows_after_cleanup": own_new,
            "nonown_new_windows": nonown_new,
            "explorer_touched": False,
            "gimp_qgis_touched": False,
            "existing_user_sumatrapdf_present_before": False,
        },
        "cleanup_ok": cleanup_ok,
        "guard_violations": len(nonown_new) + len(own_new) + len(alive),
    }
    ok = bool(stats["n_unique_sha256"] >= 12 and stats["n_screens_with_print_gt"] >= 12 and
              stats["n_annotations"] >= 200 and stats["n_print_gt_boxes"] >= 12 and
              sizes_ok and cleanup_ok and stats["guard_violations"] == 0)
    verdict = "755-capture-ok" if ok else "partial"
    res = {
        "status": "ok",
        "verdict": verdict,
        "meta": {
            "note": "M755 targeted SumatraPDF 打印 toolbar data collection (collection-only, 0 train/0 live): 12 own temp PDFs x main/find_bar/goto_page states; own maximized SumatraPDF + own temp PDF/profile only; UIA used for GT annotations only (not policy input); existing user process abort check; own process kill_tree + temp PDF cleanup; non-own window snapshot guard; explicitly SumatraPDF no longer held-out once this data is used for training.",
            "seconds": round(time.time() - t_all, 1),
            "state_version_before": 1012,
            "target_prints_gt": PRINT_GT_EXPECTED,
            "vocab80_note": "norm_label via M687; print (Ctrl + P) normalizes to 打印",
            "no_training": True, "no_live_eval": True,
            "desktop_probe_size": [probe.width, probe.height],
        },
        "stats": stats,
        "screens": screens,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[verdict] {verdict} unique={stats['n_unique_sha256']} screens_print={stats['n_screens_with_print_gt']} "
          f"anns={stats['n_annotations']} print_gt={stats['n_print_gt_boxes']} cleanup_ok={cleanup_ok} "
          f"guard={stats['guard_violations']} elapsed={res['meta']['seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)


def M736_client_rect(h):
    l, t, r, b = win32gui.GetClientRect(h)
    ox, oy = win32gui.ClientToScreen(h, (0, 0))
    return [ox + l + 2, oy + t + 2, ox + r - 2, oy + b - 2]


if __name__ == "__main__":
    main()
