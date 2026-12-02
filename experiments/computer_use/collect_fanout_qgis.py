"""D1 采集：在同一个屏幕状态下扇出多个目标（QGIS 菜单栏 + 各菜单项）。

与历史示范的区别：历史每条 demo 只点一个目标；这里**同一张截图配多个目标**，
这是训练"按指令定位"唯一能排除布局捷径的数据形态（见 P5/P8 结论）。

安全约束：
  - 只点**菜单栏**（打开下拉），从不点下拉里的条目；
  - 每轮结束按 Esc 收起；
  - 不修改任何文件、不触发保存。

用法：
    python experiments/computer_use/collect_fanout_qgis.py --max-menus 3 --dry-run
    python experiments/computer_use/collect_fanout_qgis.py --max-menus 12
输出：artifacts/computer_use_inloop/fanout/<ts>/{demo.json, shots/*.png}
"""
import argparse
import json
import sys
import time
from pathlib import Path

import pyautogui
from PIL import ImageGrab
from pywinauto import Application, Desktop

ROOT = Path(__file__).resolve().parents[2]
QGis = r"D:\QGIS\bin\qgis-ltr-bin.exe"
OUT_ROOT = ROOT / "artifacts/computer_use_inloop/fanout"

pyautogui.FAILSAFE = True      # 鼠标移到左上角可中断


def shot(win, path, fullscreen=False):
    """fullscreen=True 时截全屏（窗口已最大化）；否则只截窗口。"""
    if fullscreen:
        img = ImageGrab.grab(all_screens=False)
    else:
        img = win.capture_as_image()
    img.save(path)
    return list(img.size)


def find_qgis(timeout=180):
    """返回 QGIS 主窗口的 handle（用 Desktop 找，再 connect 成可操作的 wrapper）。"""
    t0 = time.time()
    while time.time() - t0 < timeout:
        for w in Desktop(backend="uia").windows():
            try:
                if "QGIS" in (w.window_text() or "") and w.is_visible():
                    return w.handle
            except Exception:                                # noqa: BLE001
                continue
        time.sleep(2)
    return None


def attach(handle):
    app = Application(backend="uia").connect(handle=handle, timeout=30)
    return app.window(handle=handle)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-menus", type=int, default=12)
    ap.add_argument("--max-items", type=int, default=12, help="每个菜单最多记多少个条目")
    ap.add_argument("--dry-run", action="store_true", help="只枚举菜单栏，不点击")
    ap.add_argument("--exe", default=QGis)
    ap.add_argument("--fullscreen", action="store_true",
                    help="最大化窗口并截全屏，与历史训练数据同框（推荐）")
    args = ap.parse_args()

    ts = time.strftime("%Y%m%d_%H%M%S")
    out = OUT_ROOT / ts
    (out / "shots").mkdir(parents=True, exist_ok=True)

    handle = find_qgis(timeout=1)
    if handle is None:
        print(f"[launch] {args.exe}")
        Application(backend="uia").start(args.exe, timeout=60)
        handle = find_qgis(timeout=240)
    if handle is None:
        print("[error] 找不到 QGIS 窗口")
        return 1
    win = attach(handle)

    try:
        win.maximize()
        time.sleep(1.5)
        try:                       # QGIS 常忽略 UIA 的 maximize，直接铺满屏幕
            win.set_window_rect(x=0, y=0, width=2560, height=1440)
            time.sleep(1.2)
        except Exception:                                    # noqa: BLE001
            pass
        if args.fullscreen:
            win.set_focus()
            time.sleep(0.8)
    except Exception as e:                                   # noqa: BLE001
        print(f"[warn] 最大化失败: {e}")

    rect = win.rectangle()
    screen = [rect.right - rect.left, rect.bottom - rect.top]
    print(f"[win] {win.window_text()!r} rect={rect}")

    bars = win.descendants(control_type="MenuBar")
    menubar = None
    for b in bars:
        try:
            if b.rectangle().width() > 100 and b.is_visible():
                menubar = b
                break
        except Exception:                                    # noqa: BLE001
            continue
    if menubar is None:
        print(f"[error] 找不到可见 MenuBar（共 {len(bars)} 个）")
        return 1
    menus = menubar.children(control_type="MenuItem")
    print(f"[menubar] {len(menus)} 项")

    rows = []
    # ---- 屏幕 1：菜单栏本身（同一屏、N 个目标） ----
    p1 = out / "shots" / "menubar.png"
    size = shot(win, p1, args.fullscreen)
    ox, oy = (0, 0) if args.fullscreen else (rect.left, rect.top)
    g1 = "menubar"
    for m in menus:
        r = m.rectangle()
        name = (m.window_text() or "").strip()
        if not name:
            continue
        rows.append({"id": f"{g1}:{len(rows)}", "screenshot": str(p1),
                     "instruction": f"Click the '{name}' menu", "action": "click",
                     "params": {"x": (r.left + r.right) // 2 - ox,
                                "y": (r.top + r.bottom) // 2 - oy},
                     "screen": size, "meta": {"app": "qgis", "group": g1,
                                              "rect": [r.left, r.top, r.right, r.bottom]}})
    print(f"[shot] menubar 图 {size}，目标 {sum(1 for x in rows if x['meta']['group']==g1)} 个")

    # ---- 同一屏：工具栏/面板上的具名控件（更大的同屏扇出） ----
    if not args.dry_run:
        p0 = out / "shots" / "main.png"
        size0 = shot(win, p0, args.fullscreen)
        g0 = "main_controls"
        n0 = 0
        seen0 = set()
        for ct in ("Button", "CheckBox", "ComboBox", "Edit", "RadioButton"):
            try:
                ctrls = win.descendants(control_type=ct)
            except Exception:                                # noqa: BLE001
                continue
            for c in ctrls:
                try:
                    t = (c.window_text() or "").strip()
                    if not t or len(t) > 40:
                        continue
                    r = c.rectangle()
                    if r.width() < 12 or r.height() < 10:
                        continue
                    if not (rect.left <= r.left and r.right <= rect.right):
                        continue
                    if r.top <= menubar.rectangle().bottom:
                        continue
                    k = (t, r.left, r.top, r.width(), r.height())
                    if k in seen0:
                        continue
                    seen0.add(k)
                    rows.append({"id": f"{g0}:{n0}", "screenshot": str(p0),
                                 "instruction": f"Click the '{t}' {ct.lower()}", "action": "click",
                                 "params": {"x": (r.left + r.right) // 2 - ox,
                                            "y": (r.top + r.bottom) // 2 - oy},
                                 "screen": size0, "meta": {"app": "qgis", "group": g0,
                                                           "rect": [r.left, r.top, r.right, r.bottom]}})
                    n0 += 1
                except Exception:                            # noqa: BLE001
                    continue
        print(f"[shot] 主界面图 {size0}，具名控件 {n0} 个")
    if args.dry_run:
        print("[dry-run] 不点击，结束")
        return 0

    # ---- 屏幕 2..N：逐个打开菜单，记录其中条目 ----
    for mi, m in enumerate(menus[:args.max_menus]):
        name = (m.window_text() or "").strip()
        if not name:
            continue
        try:
            m.click_input()
        except Exception as e:                               # noqa: BLE001
            print(f"  [{name}] 点击失败: {e}")
            continue
        mbar_bottom = menubar.rectangle().bottom
        # 采集最多两次：第一次若为 0（菜单没打开/被 Esc 打断），重试一次
        for attempt in range(2):
            p = out / "shots" / f"menu_{mi:02d}.png"
            size = shot(win, p, args.fullscreen)
            g = f"menu_{mi:02d}"
            n = 0
            try:
                items = win.descendants(control_type="MenuItem")
            except Exception:                                # noqa: BLE001
                items = []
            seen = set()
            new_rows = []
            for it in items:
                t = (it.window_text() or "").strip()
                if not t:
                    continue
                try:
                    r = it.rectangle()
                except Exception:                            # noqa: BLE001
                    continue
                # 只看下拉区（菜单栏下方），并去掉菜单栏自身
                if r.top < mbar_bottom or r.width() < 8 or r.height() < 4:
                    continue
                k = (t, r.left, r.top, r.right, r.bottom)
                if k in seen:
                    continue
                seen.add(k)
                new_rows.append({"id": f"{g}:{len(new_rows)}", "screenshot": str(p),
                                 "instruction": f"Click the '{t}' menuitem", "action": "click",
                                 "params": {"x": (r.left + r.right) // 2 - ox,
                                            "y": (r.top + r.bottom) // 2 - oy},
                                 "screen": size, "meta": {"app": "qgis", "group": g,
                                                          "rect": [r.left, r.top, r.right, r.bottom]}})
                if len(new_rows) >= args.max_items:
                    break
            n = len(new_rows)
            if n > 0:
                rows.extend(new_rows)
                break
            # 没抓到 → 重新点开再试
            try:
                pyautogui.press("esc")
                time.sleep(0.3)
                m.click_input()
                time.sleep(1.6)
            except Exception:                                # noqa: BLE001
                break
        pyautogui.press("esc")
        time.sleep(0.4)
        print(f"  [{name}] 记录 {n} 个条目")

    (out / "demo.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    groups = {}
    for r in rows:
        groups.setdefault(r["meta"]["group"], set()).add((r["params"]["x"], r["params"]["y"]))
    print(f"[out] {out / 'demo.json'}  rows={len(rows)}  groups={len(groups)}")
    print("      每组目标数:", {k: len(v) for k, v in groups.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
