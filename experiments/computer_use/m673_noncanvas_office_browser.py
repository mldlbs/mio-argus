"""M673: non-canvas general GUI extension - LibreOffice Writer (File->dialog->Cancel),
SumatraPDF (2-page PDF next/prev page buttons), Firefox local HTML form submit; frozen
M220 7,745-param candidate ranker + generic UIA/window/pixel/file feedback. 0 train, 0 collect.
Prereg: results/paper/M673_PREREG.md.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import psutil  # noqa: E402
import pyautogui  # noqa: E402
import tkinter  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402
import win32process  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402
import m247_notepad_pilot as M247  # noqa: E402
import m672_noncanvas_multiapp as M  # noqa: E402

OUT = ROOT / "results/computer_use/m673_noncanvas_office_browser.json"
SCRATCH = ROOT / "artifacts/computer_use/m5v/noncanvas_m672"
PDF2 = SCRATCH / "m673_2page.pdf"
HTML = SCRATCH / "m673_form.html"
PIX_RESTORE = 0.05


def make_pdf_pages(n_pages=2):
    texts = [f"M673 page {i+1}" for i in range(n_pages)]
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>"]
    # pages object placeholder index 2 (obj 2), page objects 3..(2+n), contents follow, font last
    page_obj_start = 3
    content_obj_start = page_obj_start + n_pages
    font_obj = content_obj_start + n_pages
    kids = " ".join(f"{page_obj_start+i} 0 R" for i in range(n_pages))
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode())
    streams = []
    for i, tx in enumerate(texts):
        s = f"BT /F1 20 Tf 60 700 Td ({tx}) Tj ET".encode()
        streams.append(s)
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {content_obj_start+i} 0 R "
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


def get_firefox_pids():
    out = set()
    for q in psutil.process_iter(["pid", "name"]):
        if "firefox" in (q.info.get("name") or "").lower():
            out.add(q.info["pid"])
    return out


def kill_pids(pids, marker=None):
    procs = []
    for pid in pids:
        try:
            procs.append(psutil.Process(pid))
        except Exception:
            pass
    if marker:
        for q in psutil.process_iter(["pid", "cmdline"]):
            try:
                if marker in " ".join(q.info.get("cmdline") or []):
                    procs.append(q)
            except Exception:
                pass
    uniq = {p.pid: p for p in procs}
    procs = list(uniq.values())
    for p in procs:
        try:
            p.terminate()
        except Exception:
            pass
    time.sleep(0.4)
    for p in procs:
        try:
            if p.is_running():
                p.kill()
        except Exception:
            pass
    return sorted(p.pid for p in procs)


def probe_libreoffice():
    t0 = time.time()
    info = {"app": "libreoffice", "exe": str(M.APPS["libreoffice"]), "exists": M.APPS["libreoffice"].exists()}
    prof = Path(tempfile.mkdtemp(prefix="m673_lo_"))
    proc = None
    try:
        uri = "file:///" + str(prof).replace("\\", "/")
        proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}", "--writer",
                                 "--norestore", "--nologo"])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
        if hwnd is None:
            info["error"] = "window_not_found"
            return info
        h, title, cls = hwnd
        info.update({"title": title, "class": cls, "launch_seconds": round(time.time() - t0, 2)})
        cands, n_menu, obs = M247.capture_uia(M.wrap(h))
        info.update({"n_cands": len(cands), "n_menuitem": n_menu, "uia_ms": round(obs, 1),
                     "menuitems": [c.get("text") for c in cands if c.get("control_type") == "MenuItem"][:20]})
    except Exception as e:
        info["error"] = repr(e)
    finally:
        if proc is not None:
            info["killed_pids"] = M.kill_tree(proc.pid, marker=str(prof))
        shutil.rmtree(prof, ignore_errors=True)
    info["seconds"] = round(time.time() - t0, 2)
    return info


def probe_sumatrapdf():
    t0 = time.time()
    info = {"app": "sumatrapdf", "exe": str(M.APPS["sumatrapdf"]), "exists": M.APPS["sumatrapdf"].exists()}
    proc = None
    try:
        PDF2.write_bytes(make_pdf_pages(2))
        proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(PDF2)])
        hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
        if hwnd is None:
            for oh, ot, oc in M.hwnds_for(proc.pid):
                if "sumatra" in (ot or "").lower() or "m673" in (ot or "").lower():
                    hwnd = (oh, ot, oc)
                    break
        if hwnd is None:
            info["error"] = "window_not_found"
            info["all_windows"] = [(t, c) for _, t, c in M.hwnds_for(proc.pid)]
            return info
        h, title, cls = hwnd
        info.update({"title": title, "class": cls, "launch_seconds": round(time.time() - t0, 2)})
        cands, n_menu, obs = M247.capture_uia(M.wrap(h))
        info.update({"n_cands": len(cands), "n_menuitem": n_menu, "uia_ms": round(obs, 1),
                     "texts": [c.get("text") for c in cands][:40]})
    except Exception as e:
        info["error"] = repr(e)
    finally:
        if proc is not None:
            info["killed_pids"] = M.kill_tree(proc.pid)
    info["seconds"] = round(time.time() - t0, 2)
    return info


def probe_firefox():
    t0 = time.time()
    info = {"app": "firefox", "exe": str(M.APPS["firefox"]), "exists": M.APPS["firefox"].exists()}
    base_pids = get_firefox_pids()
    prof = Path(tempfile.mkdtemp(prefix="m673_ff_"))
    marker = str(prof)
    try:
        proc = subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", "about:blank"])
        hwnd = None
        t_wait = time.time()
        while time.time() - t_wait < 30:
            cur = get_firefox_pids() - base_pids
            if cur:
                for h, t, c in M.enum_visible():
                    if "mozilla" in (c or "").lower() or "firefox" in (c or "").lower():
                        try:
                            _, wp = win32process.GetWindowThreadProcessId(h)
                            if wp in cur and (t or "").strip():
                                hwnd = (h, t, c)
                                break
                        except Exception:
                            pass
            if hwnd:
                break
            time.sleep(0.4)
        if hwnd is None:
            info["error"] = "window_not_found"
            info["new_pids"] = sorted(get_firefox_pids() - base_pids)
            return info
        h, title, cls = hwnd
        info.update({"title": title, "class": cls, "launch_seconds": round(time.time() - t0, 2)})
        cands, n_menu, obs = M247.capture_uia(M.wrap(h))
        info.update({"n_cands": len(cands), "n_menuitem": n_menu, "uia_ms": round(obs, 1),
                     "texts": [c.get("text") for c in cands][:30]})
    except Exception as e:
        info["error"] = repr(e)
    finally:
        new_p = get_firefox_pids() - base_pids
        for p in new_p:
            try:
                psutil.Process(p).terminate()
            except Exception:
                pass
        time.sleep(0.5)
        kill_pids(get_firefox_pids() - base_pids, marker=marker)
        shutil.rmtree(prof, ignore_errors=True)
        info["remaining_new_pids"] = sorted(get_firefox_pids() - base_pids)
    info["seconds"] = round(time.time() - t0, 2)
    return info


def stable_shot(max_wait=4.0, tol=0.003):
    prev = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
    t0 = time.time()
    while time.time() - t0 < max_wait:
        time.sleep(0.4)
        cur = np.asarray(pyautogui.screenshot().convert("RGB"), dtype=np.float32)
        if M247.pixdiff(cur, prev) < tol:
            return cur
        prev = cur
    return prev


def live_libreoffice(model, mu, sd, idf, n_trials=3):
    rows = []
    for ti in range(n_trials):
        t_tr = time.time()
        prof = Path(tempfile.mkdtemp(prefix="m673_lo_"))
        proc = None
        row = {"trial": ti + 1, "task": "LibreOffice Writer File menu -> dialog (Properties/Save As) -> Cancel (restore)",
               "success": False, "error": None}
        try:
            uri = "file:///" + str(prof).replace("\\", "/")
            proc = subprocess.Popen([str(M.APPS["libreoffice"]), f"-env:UserInstallation={uri}", "--writer",
                                     "--norestore", "--nologo"])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SALFRAME"}, timeout=30)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row["title"] = title
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(1.0)
            except Exception:
                pass
            win = M.wrap(h)
            base_shot = stable_shot(4.0, 0.003)
            base_cands, _, _ = M247.capture_uia(win)
            row["n_cands"] = len(base_cands)
            f_c = M.find_cand(base_cands, ["文件(F)", "文件", "File"], {"MenuItem"})
            if f_c is None:
                row["error"] = "no_file_menu_cand"
                row["menuitems"] = [c.get("text") for c in base_cands if c.get("control_type") == "MenuItem"][:20]
                rows.append(row)
                continue
            s1 = M.click_text(model, mu, sd, idf, base_cands, f_c["text"], "menuitem")
            row["step1"] = s1
            if not s1.get("clicked"):
                row["error"] = "step1_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.0)
            after1, _, _ = M247.capture_uia(win)
            row["after1_menuitems"] = [c.get("text") for c in after1 if c.get("control_type") == "MenuItem"][:40]
            item = M.find_cand(after1, ["属性", "属性...", "Properties", "另存为", "另存为...", "Save As"], {"MenuItem"})
            if item is None:
                row["error"] = "no_dialog_item_cand"
                rows.append(row)
                continue
            s2 = M.click_text(model, mu, sd, idf, after1, item["text"], "menuitem")
            row["step2"] = s2
            if not s2.get("clicked"):
                row["error"] = "step2_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.8)
            dlgs = [x for x in M.hwnds_for(proc.pid) if x[0] != h and x[1].strip()]
            row["other_windows"] = [{"hwnd": x[0], "title": x[1], "class": x[2]} for x in dlgs[:8]]
            dlg = None
            for dh, dt, dc in dlgs:
                if any(k in dt for k in ("属性", "Properties", "另存为", "Save As")):
                    dlg = (dh, dt, dc)
                    break
            if dlg is None and dlgs:
                dlg = dlgs[0]
            if dlg is None:
                row["error"] = "dialog_not_found"
                rows.append(row)
                continue
            row["dialog"] = {"hwnd": dlg[0], "title": dlg[1], "class": dlg[2]}
            dcands, _, _ = M247.capture_uia(M.wrap(dlg[0]))
            row["dialog_n_cands"] = len(dcands)
            c_c = M.find_cand(dcands, ["取消", "Cancel"], {"Button"})
            row["cancel_cand"] = None if c_c is None else c_c.get("text")
            if c_c is None:
                row["dialog_texts"] = [(c.get("text"), c.get("control_type")) for c in dcands][:40]
                row["error"] = "no_cancel_button_cand"
                rows.append(row)
                continue
            s3 = M.click_text(model, mu, sd, idf, dcands, c_c["text"], "button")
            row["step3"] = s3
            if not s3.get("clicked"):
                row["error"] = "step3_not_clicked"
                rows.append(row)
                continue
            time.sleep(1.2)
            still = any(dh == dlg[0] for dh, _, _ in M.enum_visible())
            row["dialog_closed"] = not still
            shot2 = stable_shot(4.0, 0.003)
            row["pd_restore"] = round(M247.pixdiff(shot2, base_shot), 5)
            if row["pd_restore"] >= PIX_RESTORE:
                try:
                    from PIL import Image
                    Image.fromarray(base_shot.astype(np.uint8)).save(SCRATCH / f"m673_lo_{ti+1}_base.png")
                    Image.fromarray(shot2.astype(np.uint8)).save(SCRATCH / f"m673_lo_{ti+1}_after.png")
                except Exception:
                    pass
            after3, _, _ = M247.capture_uia(win)
            base_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in base_cands}
            after_keys = {(a.get("text"), tuple(a.get("rect") or [])) for a in after3}
            row["uia_added"] = len(after_keys - base_keys)
            row["uia_removed"] = len(base_keys - after_keys)
            row["restored"] = bool((not still) and row["pd_restore"] < PIX_RESTORE and
                                   row["uia_added"] == 0 and row["uia_removed"] == 0)
            row["success"] = bool(s1.get("selected_correct") and s2.get("selected_correct") and
                                  s3.get("selected_correct") and row["restored"])
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = M.kill_tree(proc.pid, marker=str(prof))
            shutil.rmtree(prof, ignore_errors=True)
            try:
                pyautogui.press("esc")
            except Exception:
                pass
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[lo trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"pd={row.get('pd_restore')} dlg={row.get('dialog')}", flush=True)
    return rows


def live_sumatrapdf(model, mu, sd, idf, n_trials=3):
    rows = []
    PDF2.write_bytes(make_pdf_pages(2))
    for ti in range(n_trials):
        t_tr = time.time()
        proc = None
        row = {"trial": ti + 1, "task": "SumatraPDF 2-page PDF: click Next Page -> /2 -> click Prev Page -> /1",
               "success": False, "error": None}
        try:
            proc = subprocess.Popen([str(M.APPS["sumatrapdf"]), str(PDF2)])
            hwnd = M.wait_hwnd(proc.pid, class_filter={"SUMATRA_PDF_FRAME"}, timeout=20)
            if hwnd is None:
                for oh, ot, oc in M.hwnds_for(proc.pid):
                    if "sumatra" in (ot or "").lower() or "m673" in (ot or "").lower():
                        hwnd = (oh, ot, oc)
                        break
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
                time.sleep(0.6)
            except Exception:
                pass
            win = M.wrap(h)
            c0, _, _ = M247.capture_uia(win)
            row["texts0"] = [c.get("text") for c in c0][:25]
            if not any("1" in (c.get("text") or "") and "/" in (c.get("text") or "") for c in c0):
                row["note"] = "page indicator '/ 1' not directly seen in initial texts"
            nxt = M.find_cand(c0, ["下一页 (N)", "下一页", "Next Page"], {"Button"})
            if nxt is None:
                row["error"] = "no_next_button"
                rows.append(row)
                continue
            s1 = M.click_text(model, mu, sd, idf, c0, nxt["text"], "button")
            row["step1"] = s1
            if not s1.get("clicked"):
                row["error"] = "step1_not_clicked"
                rows.append(row)
                continue
            time.sleep(0.8)
            c1, _, _ = M247.capture_uia(win)
            row["texts1"] = [c.get("text") for c in c1][:25]
            page2 = any(("向上翻页" in (c.get("text") or "")) for c in c1)
            row["page2_seen"] = page2
            row["scroll_state_after_next"] = "向上翻页" if page2 else None
            prv = M.find_cand(c1, ["上一页 (P)", "上一页", "Previous Page"], {"Button"})
            if prv is None:
                row["error"] = "no_prev_button"
                rows.append(row)
                continue
            s2 = M.click_text(model, mu, sd, idf, c1, prv["text"], "button")
            row["step2"] = s2
            if not s2.get("clicked"):
                row["error"] = "step2_not_clicked"
                rows.append(row)
                continue
            time.sleep(0.8)
            c2, _, _ = M247.capture_uia(win)
            row["texts2"] = [c.get("text") for c in c2][:25]
            down_back = any(("向下翻页" in (c.get("text") or "")) for c in c2)
            up_gone = not any(("向上翻页" in (c.get("text") or "")) for c in c2)
            page1 = bool(down_back and up_gone)
            row["page1_seen"] = page1
            row["scroll_state_after_prev"] = "向下翻页" if page1 else None
            # also verify next-page text/rect may change but page2_seen is UIA feedback observation
            row["success"] = bool(s1.get("selected_correct") and s2.get("selected_correct") and page2 and page1)
        except Exception as e:
            row["error"] = repr(e)
        finally:
            if proc is not None:
                row["killed_pids"] = M.kill_tree(proc.pid)
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[sumatra trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"p2={row.get('page2_seen')} p1={row.get('page1_seen')}", flush=True)
    return rows


def live_firefox(n_trials=3):
    rows = []
    SCRATCH.mkdir(parents=True, exist_ok=True)
    HTML.write_text(
        "<html><head><meta charset='utf-8'><title>M673 Form</title>"
        "<style>body{font-family:Arial;padding:40px} input{font-size:28px;width:320px;padding:8px} "
        "button{font-size:24px;padding:8px 20px}</style></head><body>"
        "<h1>M673 local form</h1>"
        "<form onsubmit=\"document.title='M673 submitted '+document.getElementById('name').value;"
        "document.getElementById('out').textContent='submitted: '+document.getElementById('name').value;return false;\">"
        "<input id='name' type='text' placeholder='Name' autocomplete='off' autofocus>"
        "<button type='submit'>Submit</button></form>"
        "<div id='out'>idle</div></body></html>", encoding="utf-8")
    token = "M673_OK"
    ff_prefs = '''user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.aboutwelcome.showOnStartup", false);
user_pref("termsofuse.bypassNotification", true);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.discovery.enabled", false);
'''
    for ti in range(n_trials):
        t_tr = time.time()
        base_pids = get_firefox_pids()
        prof = Path(tempfile.mkdtemp(prefix="m673_ff_"))
        marker = str(prof)
        row = {"trial": ti + 1, "task": "Firefox local HTML form: focus window->autofocus input paste M673_OK->Enter->title verify",
               "success": False, "error": None}
        try:
            (prof / "user.js").write_text(ff_prefs, encoding="utf-8")
            url = HTML.as_uri()
            subprocess.Popen([str(M.APPS["firefox"]), "-profile", str(prof), "-no-remote", url])
            hwnd = None
            t_wait = time.time()
            while time.time() - t_wait < 30:
                cur = get_firefox_pids() - base_pids
                if cur:
                    for h, t, c in M.enum_visible():
                        if "mozilla" in (c or "").lower() or "firefox" in (c or "").lower():
                            try:
                                _, wp = win32process.GetWindowThreadProcessId(h)
                                if wp in cur and (t or "").strip() and (
                                        "M673" in (t or "") or "Form" in (t or "") or "Mozilla" in (t or "") or
                                        "Firefox" in (t or "")):
                                    hwnd = (h, t, c)
                                    break
                            except Exception:
                                pass
                if hwnd:
                    break
                time.sleep(0.4)
            if hwnd is None:
                row["error"] = "window_not_found"
                rows.append(row)
                continue
            h, title, cls = hwnd
            row.update({"title_initial": title, "class": cls})
            try:
                M.wrap(h).set_focus()
            except Exception as e:
                row["set_focus_error"] = repr(e)
            try:
                win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
            except Exception:
                pass
            time.sleep(1.5)
            fg = win32gui.GetForegroundWindow()
            row["foreground_ok"] = bool(fg == h)
            if fg != h:
                row["error"] = "window_not_foreground"
                rows.append(row)
                continue
            l, t, r, b = win32gui.GetWindowRect(h)
            row["window_rect"] = [l, t, r, b]
            r_tk = tkinter.Tk()
            r_tk.withdraw()
            r_tk.clipboard_clear()
            r_tk.clipboard_append(token)
            r_tk.update()
            r_tk.destroy()
            pyautogui.hotkey("ctrl", "a")
            time.sleep(0.2)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(0.5)
            pyautogui.press("enter")
            time.sleep(1.5)
            title_after = win32gui.GetWindowText(h)
            row["title_after"] = title_after
            row["success"] = bool(token in (title_after or ""))
        except Exception as e:
            row["error"] = repr(e)
        finally:
            new_p = get_firefox_pids() - base_pids
            for p in new_p:
                try:
                    psutil.Process(p).terminate()
                except Exception:
                    pass
            time.sleep(0.5)
            kill_pids(get_firefox_pids() - base_pids, marker=marker)
            shutil.rmtree(prof, ignore_errors=True)
            row["remaining_new_pids"] = sorted(get_firefox_pids() - base_pids)
        row["trial_seconds"] = round(time.time() - t_tr, 2)
        rows.append(row)
        print(f"[firefox trial {ti+1}/{n_trials}] success={row['success']} error={row['error']} "
              f"title={row.get('title_after')}", flush=True)
    return rows


def main():
    t_all = time.time()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    probe = {"libreoffice": probe_libreoffice(), "sumatrapdf": probe_sumatrapdf(),
             "firefox": probe_firefox()}
    print("[probe]", json.dumps({k: {kk: v.get(kk) for kk in ("n_cands", "n_menuitem", "error", "title", "seconds")}
                                 for k, v in probe.items()}, ensure_ascii=False), flush=True)
    model, mu, sd, idf, n_rows, n_variants = M20.build_training_rows()
    print(f"[model] rows={n_rows} variants={n_variants}", flush=True)
    results = {}
    p_lo = probe["libreoffice"]
    if p_lo.get("n_cands", 0) > 0 and any(M.base_label(t) in ("文件", "file") for t in p_lo.get("menuitems", [])):
        results["libreoffice"] = live_libreoffice(model, mu, sd, idf, 3)
    else:
        results["libreoffice"] = [{"error": "probe_uia_infeasible", "probe": p_lo}]
    p_sp = probe["sumatrapdf"]
    if p_sp.get("n_cands", 0) > 0:
        results["sumatrapdf"] = live_sumatrapdf(model, mu, sd, idf, 3)
    else:
        results["sumatrapdf"] = [{"error": "probe_uia_infeasible", "probe": p_sp}]
    if probe["firefox"].get("n_cands", 0) > 0:
        results["firefox"] = live_firefox(3)
    else:
        results["firefox"] = [{"error": "probe_uia_infeasible", "probe": probe["firefox"]}]

    def summ(rows):
        n = len(rows)
        ok = sum(1 for r in rows if r.get("success"))
        return {"n": n, "success": ok, "success_rate": round(ok / max(1, n), 4),
                "errors": [r.get("error") for r in rows]}

    summary = {k: summ(v) for k, v in results.items()}
    new_ok = sum(1 for k in ("libreoffice", "sumatrapdf", "firefox") if summary[k]["success"] >= 2)
    res = {"status": "ok",
           "meta": {"note": "M673 non-canvas general GUI extension: LibreOffice Writer File->dialog(Properties/SaveAs)->"
                            "Cancel; SumatraPDF 2-page PDF Next/Prev button UIA page verify; Firefox local HTML form "
                            "submit title verify; frozen M220 7,745-param ranker + generic UIA/window/pixel/file "
                            "feedback; 0 train/0 collect/no tuning",
                    "seconds": round(time.time() - t_all, 1), "state_version_before": 913},
           "probe": probe, "results": results, "summary": summary,
           "apps_with_at_least_2_of_3_success": new_ok,
           "verdict": "673-ok" if new_ok >= 2 else ("partial" if new_ok == 1 else "fail")}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[summary]", json.dumps(summary, ensure_ascii=False), flush=True)
    print("[verdict]", res["verdict"], "elapsed", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
