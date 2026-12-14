"""M2 测试应用（随机布局版）：同一按钮在不同 seed 下出现在不同位置。

满足 docs/M2_TASK_SPEC.md T1–T5；额外支持 --seed 让布局变化，
用于检验"文本→元素"是否真的学到（而不是记住固定坐标）。

--seq N：多步任务模式。启动时随机抽 N 个不同标签作为目标序列并显示在窗口里，
按序点击才算成功；点错立即重置该次尝试。

用法：python m2_app.py <state.json> [--seed 3] [--seq 3]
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
SEQ = 0
SEQ_REPEAT = 0
if "--seq" in sys.argv:
    SEQ = int(sys.argv[sys.argv.index("--seq") + 1])
if "--seq-repeat" in sys.argv:
    SEQ_REPEAT = 1
POS = "120,120"
if "--pos" in sys.argv:
    POS = sys.argv[sys.argv.index("--pos") + 1]

LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]
SPARSE = 0
LABELSET = "basic"
if "--labelset" in sys.argv:
    LABELSET = sys.argv[sys.argv.index("--labelset") + 1]
if "--sparse" in sys.argv:
    SPARSE = int(sys.argv[sys.argv.index("--sparse") + 1])
SKIN = "grid"
if "--skin" in sys.argv:
    SKIN = sys.argv[sys.argv.index("--skin") + 1]
WIDGETS = "button"
ROW_H = 44  # list row height (px)
CANVAS_W, CANVAS_H = 980, 440
if "--widgets" in sys.argv:
    WIDGETS = sys.argv[sys.argv.index("--widgets") + 1]
ROW_H = 44
if "--row-h" in sys.argv:
    ROW_H = int(sys.argv[sys.argv.index("--row-h") + 1])
LIST_ROWS = 0
if "--list-rows" in sys.argv:
    LIST_ROWS = int(sys.argv[sys.argv.index("--list-rows") + 1])
GRID = ""
JITTER = -1
if "--jitter" in sys.argv:
    JITTER = int(sys.argv[sys.argv.index("--jitter") + 1])
if "--grid" in sys.argv:
    GRID = sys.argv[sys.argv.index("--grid") + 1]
if LABELSET == "confusable":
    LABELS = ["Copy", "Copy All", "Copy Path", "Paste", "Paste Special", "Paste Link",
              "Save", "Save As", "Save All", "Open", "Open Recent", "Open Folder"]
if LABELSET == "third20":
    LABELS = ["Attach", "Detach", "Lock", "Unlock", "Pin", "Unpin",
              "Sort", "Reverse", "Expand", "Collapse", "Centre", "Rotate",
              "Align", "Distribute", "Snap", "Offset", "Mirror", "Trim",
              "Split", "Join"]
if LABELSET == "fresh12":
    LABELS = ["Bracket", "Cascade", "Dither", "Ember", "Fathom", "Gauge",
              "Hatch", "Ingot", "Jettison", "Kernel", "Lathe", "Mantle"]
if LABELSET == "second12":
    LABELS = ["Attach", "Detach", "Lock", "Unlock", "Pin", "Unpin",
              "Sort", "Reverse", "Expand", "Collapse", "Centre", "Rotate"]
if LABELSET == "distinct30":
    # 30 个 UI 风格的标签，两两之间不存在"一个词是另一个的前缀"的关系
    LABELS = ["Accept", "Browse", "Cancel", "Delete", "Export",
              "Filter", "Group", "Hide", "Import", "Join",
              "Keep", "Layer", "Merge", "New", "Open",
              "Print", "Query", "Rename", "Save", "Trim",
              "Undo", "Validate", "Zoom", "Add Field", "Build",
              "Clip", "Dissolve", "Extract", "Flip", "Grid"]
if LABELSET == "wide":
    LABELS = ["Copy", "Copy All", "Copy Path", "Copy Link", "Copy As",
              "Paste", "Paste Special", "Paste Link", "Paste As",
              "Save", "Save As", "Save All", "Save Copy",
              "Open", "Open Recent", "Open Folder", "Open File",
              "Close", "Close All", "Close Tab",
              "New", "New File", "New Window", "New Tab",
              "Find", "Find Next", "Find All", "Replace", "Replace All", "Replace Next"]

KNOWN_LABELSETS = {"basic", "confusable", "wide", "distinct30", "wide30", "second12", "third20", "fresh12"}
if "--labelset" in sys.argv and LABELSET not in KNOWN_LABELSETS:
    raise SystemExit(f"[error] unknown --labelset {LABELSET!r}; known: {sorted(KNOWN_LABELSETS)}")

QUIET_HEADER = "--quiet-header" in sys.argv   # seq 模式也显示训练时的表头（避免分布位移）

FONT = {"confusable": 11, "wide": 9, "distinct30": 9}.get(LABELSET, 14)
if "--font" in sys.argv:
    FONT = int(sys.argv[sys.argv.index("--font") + 1])
BUTTONS = {}
LISTVIEW = [None]
TARGET = []
CLICKS = []
LAST = [None]
OK = [False]


def write(clicked=None, ok=None):
    payload = {"buttons": BUTTONS, "clicked": clicked}
    if SEQ:
        payload.update({"seq": TARGET, "clicks": CLICKS, "success": bool(ok)})
    STATE.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def reset_clicks():
    global CLICKS
    CLICKS = []
    write(None, False)


def main():
    global BUTTONS, TARGET, CLICKS
    rng = random.Random(SEED)

    root = tk.Tk()
    if WIDGETS == "check":
        root.configure(bg="#E8EEF7")
    elif WIDGETS == "radio":
        root.configure(bg="#F4EFE6")
    elif WIDGETS == "label":
        root.configure(bg="#EDF3ED")
    root.title("M2 Task App")
    px, py = (int(v) for v in POS.split(","))
    if WIDGETS == "list":
        root.geometry(f"520x640+{px}+{py}")
    elif SKIN == "column":
        root.geometry(f"320x720+{px}+{py}")
    else:
        root.geometry(f"1000x520+{px}+{py}")
    root.attributes("-topmost", True)
    if SEQ:
        if SEQ_REPEAT and SEQ > len(LABELS):
            # consecutive permutations: every block of len(LABELS) steps uses each label once,
            # so 20 steps over 12 labels = one full pass + 8 of the next pass
            TARGET = []
            while len(TARGET) < SEQ:
                block = rng.sample(LABELS, len(LABELS))
                if TARGET and block[0] == TARGET[-1]:
                    block = block[1:] + block[:1]
                TARGET.extend(block)
            TARGET = TARGET[:SEQ]
        else:
            TARGET = rng.sample(LABELS, min(SEQ, len(LABELS)))
    write(None)

    header = ("Task: click " + " → ".join(TARGET)) if (SEQ and not QUIET_HEADER) else \
             f"Click the button named in the instruction (layout #{SEED})"
    tk.Label(root, text=header, font=("Segoe UI", 15)).pack(pady=8)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0)
    canvas.pack()

    if WIDGETS == "list" and LIST_ROWS:
        LABELS[:] = LABELS[:LIST_ROWS]
    if GRID:
        _c, _r = GRID.lower().split("x")
        cols, rows = int(_c), int(_r)
    elif SKIN == "column":
        cols, rows = 1, len(LABELS)
        cw, ch = 260, 54
    elif len(LABELS) > 12:
        cols, rows = 6, 5
    elif len(LABELS) > 6:
        cols, rows = 4, 3
    else:
        cols, rows = 3, 2
    if GRID:
        cw, ch = 980 // cols, 440 // rows
    elif SKIN == "column":
        cw, ch = 260, 54
    else:
        cw, ch = 980 // cols, 440 // rows
    cells = [(c * cw, r * ch) for r in range(rows) for c in range(cols)]
    rng.shuffle(cells)
    if SPARSE:
        # 稀疏网格（M3-w）：网格/间距/裁剪都不变，只少画按钮。
        # 保留四角，保证按钮并集仍然覆盖整幅网格（否则裁剪框会缩小，实验就不成立了）。
        cols, rows = 6, 5
        cw, ch = 980 // cols, 440 // rows
        all_cells = [(c * cw, r * ch) for r in range(rows) for c in range(cols)]
        corners = [0, cols - 1, (rows - 1) * cols, rows * cols - 1]
        rest = [i for i in range(len(all_cells)) if i not in corners]
        rng.shuffle(rest)
        keep = sorted(corners + rest[:max(0, SPARSE - len(corners))])
        cells = [all_cells[i] for i in keep]

    widgets = []

    def on_click_for(label):
        global CLICKS
        LAST[0] = label
        if not SEQ:
            write(label)
            return
        CLICKS.append(label)
        ok = CLICKS == TARGET[:len(CLICKS)]
        if not ok:
            CLICKS = []
        elif len(CLICKS) == len(TARGET):
            pass          # 完成：保留 clicks 以便判定
        write(label, ok and len(CLICKS) == len(TARGET))
        OK[0] = bool(ok and len(CLICKS) == len(TARGET))
        if len(CLICKS) == len(TARGET):
            root.after(2500, reset_clicks)

    def mk(label, x0, y0):
        def on_click():
            on_click_for(label)
        if WIDGETS == "label":
            w = tk.Label(canvas, text=label, font=("Segoe UI", FONT), bg="#EDF3ED",
                         fg="#203020", width=13, anchor="center", relief="flat",
                         bd=0, highlightthickness=0, padx=4, pady=6)
            w.bind("<Button-1>", lambda _e: on_click())
        elif WIDGETS == "radio":
            _v = tk.StringVar(value="")
            w = tk.Radiobutton(canvas, text=label, variable=_v, value=label,
                               font=("Segoe UI", FONT), bg="#F4EFE6",
                               activebackground="#E7DCC8", anchor="w", width=13,
                               highlightthickness=0, command=on_click)
        elif WIDGETS == "check":
            _v = tk.IntVar()
            w = tk.Checkbutton(canvas, text=label, variable=_v, font=("Segoe UI", FONT),
                               bg="#E8EEF7", activebackground="#D8E4F5",
                               anchor="w", width=13, highlightthickness=0,
                               command=on_click)
        else:
            w = tk.Button(canvas, text=label, width=13, height=2, font=("Segoe UI", FONT),
                          command=on_click)
        if SKIN == "column":
            jx, jy = rng.randint(0, 40), 0
        elif JITTER >= 0:
            jx = rng.randint(0, JITTER)
            jy = rng.randint(0, JITTER)
        else:
            jx = rng.randint(0, 90)
            jy = rng.randint(0, 60)
        # keep the widget fully inside the canvas: a clipped last row is a different visual target
        jx = min(jx, max(0, CANVAS_W - 130 - (x0 + 30)))
        jy = min(jy, max(0, CANVAS_H - 60 - (y0 + 40)))
        w.place(x=x0 + 30 + jx, y=y0 + 40 + jy)
        widgets.append((label, w))

    if WIDGETS == "list":
        from tkinter import ttk
        style = ttk.Style()
        style.configure("ListRow.Treeview", rowheight=ROW_H, font=("Segoe UI", FONT))
        tv = ttk.Treeview(canvas, columns=(), show="tree", height=len(LABELS),
                          style="ListRow.Treeview", selectmode="browse")
        for lab in LABELS:
            tv.insert("", "end", text=lab, iid=lab)
        tv.place(x=40, y=40, width=420, height=ROW_H * len(LABELS) + 4)
        LISTVIEW[0] = tv

        def on_row(event):
            iid = tv.identify_row(event.y)
            if iid:
                on_click_for(iid)
        tv.bind("<Button-1>", on_row)
    else:
        for i, lab in enumerate(LABELS):
            if SPARSE and i >= SPARSE:
                break
            x0, y0 = cells[i]
            mk(lab, x0, y0)

    def publish():
        global BUTTONS
        root.update_idletasks()
        BUTTONS = {}
        tv = LISTVIEW[0]
        if tv is not None:
            x = tv.winfo_rootx() + tv.winfo_width() // 2
            y0 = tv.winfo_rooty()
            for i, lab in enumerate(LABELS):
                BUTTONS[lab] = [x, int(y0 + ROW_H * i + ROW_H // 2)]
            write(LAST[0], OK[0])
            return
        for lab, w in widgets:
            x = w.winfo_rootx() + w.winfo_width() // 2
            y = w.winfo_rooty() + w.winfo_height() // 2
            BUTTONS[lab] = [x, y]
        write(LAST[0], OK[0])

    def tick():
        publish()
        root.after(1200, tick)

    root.after(700, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
