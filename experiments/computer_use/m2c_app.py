"""m2c_app: a THIRD synthetic program whose targets are NOT on a uniform lattice (M29).

Two programs ago the recipe transferred zero-shot to a canvas-drawn second program, but both shared a 4x3
uniform lattice - so "the model found cell k by index" remained a live explanation. This program keeps the
same window, crop and click protocol, and keeps every row pitch inside the known safe band, but the targets
sit in four different visual roles:

  toolbar strip  (top, small flat buttons with an icon square, horizontal)
  left tree      (indented rows with a folder glyph, 100px vertical pitch)
  details panel  (right, key/value rows)
  status bar     (bottom, smallest type, low contrast)

Same state-json protocol and CLI as m2/m2b, so the same runner and the same comparison apply.
"""
import json
import random
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2c_state.json")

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

LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot",
          "Golf", "Hotel", "India", "Juliet", "Kilo", "Lima"]
LABELSET = "basic"
if "--labelset" in sys.argv:
    LABELSET = sys.argv[sys.argv.index("--labelset") + 1]
if LABELSET == "confusable":
    LABELS = ["Copy", "Copy All", "Copy Path", "Paste", "Paste Special", "Paste Link",
              "Save", "Save As", "Save All", "Open", "Open Recent", "Open Folder"]
if LABELSET == "distinct30":
    LABELS = ["Accept", "Browse", "Cancel", "Delete", "Export",
              "Filter", "Group", "Hide", "Import", "Join",
              "Keep", "Layer", "Merge", "New", "Open",
              "Print", "Query", "Rename", "Save", "Trim",
              "Undo", "Validate", "Zoom", "Add Field", "Build",
              "Clip", "Dissolve", "Extract", "Flip", "Grid"]
if LABELSET == "second12":
    LABELS = ["Attach", "Detach", "Lock", "Unlock", "Pin", "Unpin",
              "Sort", "Reverse", "Expand", "Collapse", "Centre", "Rotate"]
if LABELSET == "fresh12":
    LABELS = ["Bracket", "Cascade", "Dither", "Ember", "Fathom", "Gauge",
              "Hatch", "Ingot", "Jettison", "Kernel", "Lathe", "Mantle"]

KNOWN_LABELSETS = {"basic", "confusable", "wide", "distinct30", "wide30", "second12", "third20", "fresh12"}
if "--labelset" in sys.argv and LABELSET not in KNOWN_LABELSETS:
    raise SystemExit(f"[error] unknown --labelset {LABELSET!r}; known: {sorted(KNOWN_LABELSETS)}")

QUIET_HEADER = "--quiet-header" in sys.argv
FONT = 11
if "--font" in sys.argv:
    FONT = int(sys.argv[sys.argv.index("--font") + 1])

# light "file manager" shell - deliberately plain, the interest is the layout, not the palette
BG = "#F7F8FA"
BAR = "#E4E8EE"
PANEL = "#FFFFFF"
TREE = "#FAFBFC"
FG = "#1C2430"
DIM = "#6B7787"
ACCENT = "#2C6FB5"

BUTTONS = {}
REGION = {}
TARGET = []
CLICKS = []
LAST = [None]
OK = [False]


def write(clicked=None, ok=None):
    payload = {"buttons": BUTTONS, "clicked": clicked}
    if SEQ:
        payload.update({"seq": TARGET, "clicks": CLICKS, "success": bool(ok)})
    STATE.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def main():
    global BUTTONS, TARGET, CLICKS
    rng = random.Random(SEED)

    root = tk.Tk()
    root.title("M2 Task App")
    root.configure(bg=BG)
    px, py = (int(v) for v in POS.split(","))
    root.geometry(f"1000x520+{px}+{py}")
    root.attributes("-topmost", True)

    if SEQ:
        if SEQ_REPEAT and SEQ > len(LABELS):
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
             f"Workspace #{SEED}"
    tk.Label(root, text=header, font=("Segoe UI", 13), bg=BG, fg=FG).pack(pady=5)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0, bg=BG)
    canvas.pack()

    # ---- regions: 4 toolbar + 4 tree + 2 details + 2 status = 12
    labels = list(LABELS)
    rng.shuffle(labels)
    groups = [("toolbar", labels[0:4]), ("tree", labels[4:7]),
              ("details", labels[7:10]), ("status", labels[10:12])]

    items = []
    TEXTIDS = {}

    # toolbar strip
    canvas.create_rectangle(0, 0, 980, 62, fill=BAR, outline="")
    for i, lab in enumerate(dict(groups)["toolbar"]):
        x = 60 + i * 240 + rng.randint(-8, 8)
        y = 31 + rng.randint(-3, 3)
        canvas.create_rectangle(x - 26, y - 14, x - 6, y + 6, fill="#C9D4E2", outline="#9FB0C4")
        tid = canvas.create_text(x + 8, y, text=lab, fill=FG, font=("Segoe UI", FONT))
        rid = canvas.create_rectangle(x - 30, y - 18, x + 74, y + 18, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, "toolbar"))
        TEXTIDS[lab] = tid

    # left tree
    canvas.create_rectangle(16, 76, 306, 420, fill=TREE, outline="#C9D1DB")
    for i, lab in enumerate(dict(groups)["tree"]):
        cy = 140 + i * 110
        indent = 34 + (0 if i % 2 else 16)
        glyph = canvas.create_text(indent - 14, cy, text="▸", fill=DIM, font=("Segoe UI", 11))
        tid = canvas.create_text(indent + 26, cy, text=lab, fill=FG, font=("Segoe UI", FONT + 1), anchor="w")
        rid = canvas.create_rectangle(22, cy - 26, 300, cy + 26, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(glyph, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, "tree"))
        TEXTIDS[lab] = tid

    # details panel (right)
    canvas.create_rectangle(322, 76, 964, 420, fill=PANEL, outline="#C9D1DB")
    for i, lab in enumerate(dict(groups)["details"]):
        cy = 140 + i * 120
        canvas.create_text(360, cy, text="Field", fill=DIM, font=("Segoe UI", 10), anchor="w")
        tid = canvas.create_text(360, cy + 36, text=lab, fill=FG, font=("Segoe UI", FONT + 1), anchor="w")
        rid = canvas.create_rectangle(348, cy + 12, 560, cy + 60, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, "details"))
        TEXTIDS[lab] = tid

    # status bar
    canvas.create_rectangle(0, 424, 980, 440, fill="#DDE3EA", outline="")
    for i, lab in enumerate(dict(groups)["status"]):
        x = 200 + i * 260 + rng.randint(-10, 10)
        tid = canvas.create_text(x, 432, text=lab, fill="#444E5C", font=("Segoe UI", 9))
        rid = canvas.create_rectangle(x - 70, 424, x + 70, 440, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, "status"))
        TEXTIDS[lab] = tid

    def refresh():
        for lab, rid, _region in items:
            sel = lab in CLICKS or (not SEQ and LAST[0] == lab)
            canvas.itemconfigure(rid, fill=ACCENT if sel else "")

    def on_click(label):
        global CLICKS
        LAST[0] = label
        if not SEQ:
            refresh()
            write(label)
            return
        CLICKS.append(label)
        ok = CLICKS == TARGET[:len(CLICKS)]
        if not ok:
            CLICKS = []
        refresh()
        write(label, ok and len(CLICKS) == len(TARGET))
        OK[0] = bool(ok and len(CLICKS) == len(TARGET))
        if len(CLICKS) == len(TARGET):
            root.after(2500, reset_clicks)

    def reset_clicks():
        global CLICKS
        CLICKS = []
        refresh()
        write(None, False)

    def publish():
        global BUTTONS, REGION
        root.update_idletasks()
        cx0, cy0 = canvas.winfo_rootx(), canvas.winfo_rooty()
        BUTTONS = {}
        REGION = {}
        for lab, rid, region in items:
            tid = TEXTIDS.get(lab)
            if tid is not None:
                bx1, by1, bx2, by2 = canvas.bbox(tid)
                BUTTONS[lab] = [int(cx0 + (bx1 + bx2) / 2), int(cy0 + (by1 + by2) / 2)]
            else:
                x1, y1, x2, y2 = canvas.coords(rid)
                BUTTONS[lab] = [int(cx0 + (x1 + x2) / 2), int(cy0 + (y1 + y2) / 2)]
            REGION[lab] = region
        write(LAST[0], OK[0])

    def tick():
        publish()
        root.after(1200, tick)

    root.after(700, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
