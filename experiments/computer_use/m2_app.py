"""M2 测试应用（随机布局版）：同一按钮在不同 seed 下出现在不同位置。

满足 docs/M2_TASK_SPEC.md T1–T5；额外支持 --seed 让布局变化，
用于检验"文本→元素"是否真的学到（而不是记住固定坐标）。

用法：python m2_app.py <state.json> [--seed 3]
"""
import json
import random
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2_state.json")
SEED = 0
if "--seed" in sys.argv:
    SEED = int(sys.argv[sys.argv.index("--seed") + 1])

LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]
BUTTONS = {}


def write(clicked=None):
    STATE.write_text(json.dumps({"buttons": BUTTONS, "clicked": clicked},
                                ensure_ascii=False), encoding="utf-8")


def main():
    global BUTTONS
    rng = random.Random(SEED)

    root = tk.Tk()
    root.title("M2 Task App")
    root.geometry("1000x520+120+120")
    root.attributes("-topmost", True)
    write(None)

    tk.Label(root, text=f"Click the button named in the instruction (layout #{SEED})",
             font=("Segoe UI", 15)).pack(pady=8)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0)
    canvas.pack()

    cells = [(c * 320, r * 200) for r in range(2) for c in range(3)]
    rng.shuffle(cells)

    widgets = []

    def mk(label, x0, y0):
        def on_click():
            write(label)
        w = tk.Button(canvas, text=label, width=13, height=2, font=("Segoe UI", 14),
                      command=on_click)
        jx = rng.randint(0, 90)
        jy = rng.randint(0, 60)
        w.place(x=x0 + 30 + jx, y=y0 + 40 + jy)
        widgets.append((label, w))

    for i, lab in enumerate(LABELS):
        x0, y0 = cells[i]
        mk(lab, x0, y0)

    def publish():
        global BUTTONS
        root.update_idletasks()
        BUTTONS = {}
        for lab, w in widgets:
            x = w.winfo_rootx() + w.winfo_width() // 2
            y = w.winfo_rooty() + w.winfo_height() // 2
            BUTTONS[lab] = [x, y]
        write(None)

    root.after(700, publish)
    root.mainloop()


if __name__ == "__main__":
    main()
