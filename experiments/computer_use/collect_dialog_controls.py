"""D1-x：采集**对话框**上的同屏多目标（一个对话框常有几十个具名控件）。

比菜单更适合做"同屏多目标"：一屏几十个可点控件，标签清晰。

安全：只读不提交——采集完按 Esc 取消，绝不点 OK/Apply。

用法：
    python experiments/computer_use/collect_dialog_controls.py --menu Settings --item Options
"""
import argparse
import json
import time
from pathlib import Path

import pyautogui
from PIL import ImageGrab
from pywinauto import Application, Desktop

ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "artifacts/computer_use_inloop/fanout"
QGis = r"D:\QGIS\bin\qgis-ltr-bin.exe"


def find(needle, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for w in Desktop(backend="uia").windows():
            try:
                if needle in (w.window_text() or "") and w.is_visible():
                    return w.handle
            except Exception:                                # noqa: BLE001
                continue
        time.sleep(1)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--menu", required=True, help="顶级菜单文字，如 Settings")
    ap.add_argument("--item", required=True, help="菜单项文字（含省略号可省略），如 Options")
    ap.add_argument("--max-controls", type=int, default=120)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    h = find("QGIS", timeout=2)
    if h is None:
        Application(backend="uia").start(QGis, timeout=60)
        h = find("QGIS", timeout=240)
    if h is None:
        print("[error] QGIS 未启动")
        return 1
    win = Application(backend="uia").connect(handle=h).window(handle=h)

    bars = [b for b in win.descendants(control_type="MenuBar") if b.rectangle().width() > 100]
    menus = bars[0].children(control_type="MenuItem")
    target_menu = next((m for m in menus if (m.window_text() or "").strip() == args.menu), None)
    if target_menu is None:
        print(f"[error] 找不到菜单 {args.menu}")
        return 1
    target_menu.click_input()
    time.sleep(0.8)

    item = None
    for it in win.descendants(control_type="MenuItem"):
        t = (it.window_text() or "").strip()
        if t.startswith(args.item) and it.rectangle().top > bars[0].rectangle().bottom:
            item = it
            break
    if item is None:
        print(f"[error] 找不到菜单项 {args.item}")
        pyautogui.press("esc")
        return 1
    print(f"[click] {args.menu} > {item.window_text()!r}")
    item.click_input()
    time.sleep(3.0)

    # 找新出现的顶层窗口（必须是 QGIS 自己的对话框）
    pid = win.element_info.process_id
    dlg_h, dlg_title = None, ""
    for w in Desktop(backend="uia").windows():
        try:
            t = w.window_text() or ""
            if w.handle == h or not w.is_visible():
                continue
            if w.element_info.process_id != pid:
                continue
            if w.element_info.control_type in ("Window", "Dialog") and t:
                r = w.rectangle()
                if 200 < r.width() and 150 < r.height():
                    dlg_h, dlg_title = w.handle, t
                    break
        except Exception:                                    # noqa: BLE001
            continue
    if dlg_h is None:
        print("[error] 没找到对话框")
        pyautogui.press("esc")
        return 1

    dlg = Application(backend="uia").connect(handle=dlg_h).window(handle=dlg_h)
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = Path(args.out) if args.out else OUT_ROOT / f"dlg_{ts}"
    (out / "shots").mkdir(parents=True, exist_ok=True)
    png = out / "shots" / "dialog.png"
    ImageGrab.grab(all_screens=False).save(png)

    rows, seen = [], set()
    for ct in ("Button", "CheckBox", "ComboBox", "Edit", "RadioButton", "TabItem", "ListItem"):
        try:
            ctrls = dlg.descendants(control_type=ct)
        except Exception:                                    # noqa: BLE001
            continue
        for c in ctrls:
            try:
                t = (c.window_text() or "").strip()
                if not t or len(t) > 40:
                    continue
                r = c.rectangle()
                if r.width() < 12 or r.height() < 10 or r.width() > 1200:
                    continue
                k = (t, r.left, r.top, ct)
                if k in seen:
                    continue
                seen.add(k)
                rows.append({"id": f"dlg:{len(rows)}",
                             "screenshot": str(png),
                             "instruction": f"Click the '{t}' {ct.lower()}",
                             "action": "click",
                             "params": {"x": (r.left + r.right) // 2,
                                        "y": (r.top + r.bottom) // 2},
                             "screen": [2560, 1440],
                             "meta": {"app": "qgis", "group": "dlg",
                                      "dialog": dlg_title,
                                      "rect": [r.left, r.top, r.right, r.bottom]}})
                if len(rows) >= args.max_controls:
                    break
            except Exception:                                # noqa: BLE001
                continue

    pyautogui.press("esc")
    time.sleep(0.6)
    (out / "demo.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {out / 'demo.json'}  dialog={dlg_title!r}  controls={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
