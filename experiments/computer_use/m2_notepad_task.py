"""M2-e 第 1 步：验证"Notepad 文本任务"的任务+验证器可用（脚本臂，不用模型）。

任务：打开 temp 文件 → 点编辑区 → 输入唯一串 → Ctrl+S → 读回文件校验。
只操作**自己新开的**窗口（按文件名标题匹配），不动用户已有的 Notepad。
"""
import subprocess
import sys
import time
from pathlib import Path

import pyautogui
from pywinauto import Application, Desktop

TMP = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode\m2_notepad")
TMP.mkdir(parents=True, exist_ok=True)


def find_window(name_hint, timeout=20):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for w in Desktop(backend="uia").windows():
            try:
                t = w.window_text() or ""
                if name_hint in t:
                    return w.handle, t
            except Exception:
                continue
        time.sleep(0.5)
    return None, ""


def main():
    ts = time.strftime("%H%M%S")
    target = TMP / f"m2_{ts}.txt"
    payload = f"MIOARGUS-{ts}"

    subprocess.Popen(["notepad.exe", str(target)])
    h, title = find_window(target.stem)
    if h is None:
        print("FAIL: 找不到新建的 Notepad 窗口")
        return 1
    print(f"[win] {title!r}")

    win = Application(backend="uia").connect(handle=h).window(handle=h)
    win.set_focus()
    time.sleep(0.8)

    # 点编辑区（窗口中心偏上）
    r = win.rectangle()
    pyautogui.click((r.left + r.right) // 2, (r.top + r.bottom) // 2)
    time.sleep(0.3)
    pyautogui.typewrite(payload, interval=0.01)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "s")
    time.sleep(1.2)

    ok = target.exists() and payload in target.read_text(encoding="utf-8", errors="replace")
    print(f"[verify] file={target.name} exists={target.exists()} "
          f"content={target.read_text(encoding='utf-8', errors='replace')[:40]!r}")
    print("RESULT:", "PASS" if ok else "FAIL")

    # 关掉自己开的窗口（内容已保存，不会有对话框）
    try:
        win.close()
    except Exception:
        pass
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
