"""m2d_app: a FOURTH synthetic program where the targets are words inside flowing text (M30).

Every program so far put targets inside a structured row (grid cell, list row, tree row, key/value row, status
bar). Real documents - a PDF viewer, a help page, a web article - instead have the target as one word in a
sentence, with no frame, an x position that depends on the preceding words, and only a line-height of vertical
separation from the words around it. This program tests exactly that.

Layout (980x440 canvas, 110px between blocks, targets inside a block share one y):
  paragraph 1  y=72   2 inline targets
  breadcrumb   y=182  3 targets along a path
  table row    y=292  3 targets in three cells
  paragraph 2  y=402  4 inline targets

No borders, no fills, no underlines: the only signal is the word itself. Same state protocol and CLI as the other
programs, so the same runner applies.
"""
import json
import random
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2d_state.json")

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
FONT = 12
if "--font" in sys.argv:
    FONT = int(sys.argv[sys.argv.index("--font") + 1])

BG = "#FCFCFA"
INK = "#1A1A1A"
DIM = "#8A8A8A"

BUTTONS = {}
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
             f"Document #{SEED}"
    tk.Label(root, text=header, font=("Segoe UI", 12), bg=BG, fg=INK).pack(pady=4)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0, bg=BG)
    canvas.pack()

    labels = list(LABELS)
    rng.shuffle(labels)
    blocks = [("p1", labels[0:2]), ("crumb", labels[2:5]),
              ("table", labels[5:8]), ("p2", labels[8:12])]

    items = []

    def word(lab, x, y, anchor="w", font=None):
        """A clickable word with no visual affordance beyond being text."""
        tid = canvas.create_text(x, y, text=lab, fill=INK, anchor=anchor,
                                 font=("Segoe UI", font or FONT))
        bx1, by1, bx2, by2 = canvas.bbox(tid)
        rid = canvas.create_rectangle(bx1 - 6, by1 - 5, bx2 + 6, by2 + 5, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, tid))
        return tid

    def body(text, x, y, anchor="w", font=None, fill=INK):
        return canvas.create_text(x, y, text=text, fill=fill, anchor=anchor,
                                  font=("Segoe UI", font or FONT))

    # ---- paragraph 1: five words of preamble, then two targets separated by more prose
    P1 = blocks[0][1]
    body("To keep the layout tidy, first", 40, 72)
    word(P1[0], 290 + rng.randint(-10, 10), 72)
    body("the panel, then", 372 + rng.randint(-6, 6), 72)
    word(P1[1], 520 + rng.randint(-30, 30), 72)
    body("before closing.", 660, 72, fill=DIM)

    # ---- breadcrumb: Home > Projects > a > b > c
    C = blocks[1][1]
    body("Home", 40, 182, fill=DIM)
    body("›", 96, 182, fill=DIM)
    body("Projects", 118, 182, fill=DIM)
    body("›", 200, 182, fill=DIM)
    x = 224
    for i, lab in enumerate(C):
        word(lab, x + rng.randint(0, 14), 182)
        x += 150
        body("›", x - 66, 182, fill=DIM)

    # ---- table row: three cells with a header word above
    T = blocks[2][1]
    body("Name", 40, 250, fill=DIM, font=10)
    body("State", 380, 250, fill=DIM, font=10)
    body("Owner", 700, 250, fill=DIM, font=10)
    canvas.create_line(40, 268, 940, 268, fill="#DDD")
    word(T[0], 40 + rng.randint(0, 20), 292)
    word(T[1], 380 + rng.randint(0, 20), 292)
    word(T[2], 700 + rng.randint(0, 20), 292)

    # ---- paragraph 2: four inline targets in a longer sentence.
    # Fixed slots, prose confined to the gaps, so nothing runs past the 980px canvas.
    P2 = blocks[3][1]
    body("When the batch finishes", 40, 402)
    word(P2[0], 250 + rng.randint(-6, 6), 402)
    body("you can", 332 + rng.randint(-4, 4), 402)
    word(P2[1], 420 + rng.randint(-6, 6), 402)
    body("the list or", 522 + rng.randint(-4, 4), 402)
    word(P2[2], 622 + rng.randint(-6, 6), 402)
    body("each entry", 706 + rng.randint(-4, 4), 402)
    word(P2[3], 812 + rng.randint(-6, 6), 402)

    def refresh():
        for lab, rid, tid in items:
            sel = lab in CLICKS or (not SEQ and LAST[0] == lab)
            if sel:
                canvas.itemconfigure(tid, fill="#1F6FB2")
                canvas.itemconfigure(rid, fill="#E4EFFA", outline="")
            else:
                canvas.itemconfigure(tid, fill=INK)
                canvas.itemconfigure(rid, fill="", outline="")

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
        global BUTTONS
        root.update_idletasks()
        cx0, cy0 = canvas.winfo_rootx(), canvas.winfo_rooty()
        BUTTONS = {}
        for lab, _rid, tid in items:
            bx1, by1, bx2, by2 = canvas.bbox(tid)
            BUTTONS[lab] = [int(cx0 + (bx1 + bx2) / 2), int(cy0 + (by1 + by2) / 2)]
        write(LAST[0], OK[0])

    def tick():
        publish()
        root.after(1200, tick)

    root.after(700, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
