"""M2 测试应用：带文字按钮，点击后把状态写入 JSON（终局可机械判定）。

满足 docs/M2_TASK_SPEC.md：
  T1 按钮文字可见；T2 状态写文件可校验；T3 独立进程；T4 每次可 reset；T5 每个按钮唯一。

额外：启动后把**每个按钮的中心坐标**写进同一个 JSON 的 `buttons` 字段，
供脚本臂（oracle）使用；模型臂不使用该字段（只吃像素）。

用法：python m2_app.py <state.json>
"""
import json
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2_state.json")
LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]

BUTTONS = {}


def write(clicked=None):
    STATE.write_text(json.dumps({"buttons": BUTTONS, "clicked": clicked},
                                ensure_ascii=False), encoding="utf-8")


def main():
    global BUTTONS
    root = tk.Tk()
    root.title("M2 Task App")
    root.geometry("900x420+140+140")
    root.attributes("-topmost", True)
    write(None)

    tk.Label(root, text="Click the button named in the instruction",
             font=("Segoe UI", 16)).pack(pady=10)
    frame = tk.Frame(root)
    frame.pack(expand=True)

    widgets = []

    def mk(label, r, c):
        def on_click():
            write(label)
        w = tk.Button(frame, text=label, width=14, height=3, font=("Segoe UI", 14),
                      command=on_click)
        w.grid(row=r, column=c, padx=14, pady=12)
        widgets.append((label, w))

    for i, lab in enumerate(LABELS):
        mk(lab, i // 3, i % 3)

    def publish():
        global BUTTONS
        root.update_idletasks()
        BUTTONS = {}
        for lab, w in widgets:
            x = w.winfo_rootx() + w.winfo_width() // 2
            y = w.winfo_rooty() + w.winfo_height() // 2
            BUTTONS[lab] = [x, y]
        write(None)

    root.after(600, publish)
    root.mainloop()


if __name__ == "__main__":
    main()
