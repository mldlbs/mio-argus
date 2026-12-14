"""m2e_app: a FIFTH synthetic program where the targets sit among distractors (M31).

The first four programs were clean: distinct words, roomy spacing, no look-alikes. Real UIs are not. This one keeps
every structural property that already worked (row pitch 100-110px, legible type) and adds the interference that
matters:

  * near-miss words that are superstrings of the targets (Attached vs Attach, Locked vs Lock, ...)
  * unrelated UI words (Copy, Paste, Save, ...) in the same list
  * grid lines and non-target icons
  * one block at 10pt

Four blocks of three targets each; the point is not layout (M29/M30 covered that) but discrimination.
"""
import json
import random
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2e_state.json")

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

# near-miss distractors: superstrings of the second12 targets
NEAR = {"Attach": "Attached", "Detach": "Detached", "Lock": "Locked", "Unlock": "Unlocked",
        "Pin": "Pinned", "Unpin": "Unpinned", "Sort": "Sorting", "Reverse": "Reversed",
        "Expand": "Expanded", "Collapse": "Collapsed", "Centre": "Centred", "Rotate": "Rotating"}
OTHER = ["Copy", "Paste", "Save", "Open", "Find", "Close", "Print", "New",
         "Zoom", "Share", "Export", "Delete"]

AFFORD = 0
if "--affordance" in sys.argv:
    AFFORD = int(sys.argv[sys.argv.index("--affordance") + 1])
DISTRACT = "near"
if "--distract" in sys.argv:
    DISTRACT = sys.argv[sys.argv.index("--distract") + 1]
KNOWN_LABELSETS = {"basic", "confusable", "wide", "distinct30", "wide30", "second12", "third20", "fresh12"}
if "--labelset" in sys.argv and LABELSET not in KNOWN_LABELSETS:
    raise SystemExit(f"[error] unknown --labelset {LABELSET!r}; known: {sorted(KNOWN_LABELSETS)}")

QUIET_HEADER = "--quiet-header" in sys.argv
FONT = 12
if "--font" in sys.argv:
    FONT = int(sys.argv[sys.argv.index("--font") + 1])

BG = "#FFFFFF"
INK = "#202020"
DIM = "#9AA3AD"
GREY = "#C9CFD6"

BUTTONS = {}
TARGET = []
CLICKS = []
LAST = [None]
OK = [False]


if DISTRACT == "other":
    NEAR = {k: OTHER[i % len(OTHER)] for i, k in enumerate(sorted(NEAR))}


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
             f"Asset browser #{SEED}"
    tk.Label(root, text=header, font=("Segoe UI", 12), bg=BG, fg=INK).pack(pady=4)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0, bg=BG)
    canvas.pack()

    labels = list(LABELS)
    rng.shuffle(labels)
    groups = [labels[0:3], labels[3:6], labels[6:9], labels[9:12]]
    distract = list(OTHER)
    rng.shuffle(distract)

    items = []           # (label, rid, tid, block)

    def word(lab, x, y, block, font, fill=INK, anchor="w", clickable=True):
        weight = "bold" if (AFFORD and clickable) else "normal"
        tid = canvas.create_text(x, y, text=lab, fill=fill, anchor=anchor,
                                 font=("Segoe UI", font, weight))
        if not clickable:
            return tid
        bx1, by1, bx2, by2 = canvas.bbox(tid)
        if AFFORD:
            rid = canvas.create_rectangle(bx1 - 7, by1 - 5, bx2 + 7, by2 + 5,
                                          fill="#F0F5FA", outline="#8FA6BF")
            canvas.tag_lower(rid, tid)
        else:
            rid = canvas.create_rectangle(bx1 - 5, by1 - 4, bx2 + 5, by2 + 4, fill="", outline="")
        canvas.tag_bind(rid, "<Button-1>", lambda _e, l=lab: on_click(l))
        canvas.tag_bind(tid, "<Button-1>", lambda _e, l=lab: on_click(l))
        items.append((lab, rid, tid, block))
        return tid

    # ---------- block 1 (y=72): icon strip, targets among unrelated captions, faint grid lines ----------
    for gx in range(0, 981, 98):
        canvas.create_line(gx, 20, gx, 160, fill="#EFF2F5")
    for gy in (30, 80, 130):
        canvas.create_line(0, gy, 980, gy, fill="#EFF2F5")
    caps = ([] if DISTRACT == "none" else distract[:5]) + list(groups[0])
    rng.shuffle(caps)
    for i, cap in enumerate(caps):
        cx = 40 + i * 122 + rng.randint(-5, 5)
        cy = 72 + rng.randint(-3, 3)
        canvas.create_rectangle(cx - 46, cy - 13, cx - 24, cy + 9, fill="#DCE3EA", outline="#B9C3CE")
        canvas.create_oval(cx - 41, cy - 8, cx - 29, cy + 4, fill="#AEBAC7", outline="")
        if cap in groups[0]:
            word(cap, cx - 14, cy, "icons", 11)
        else:
            word(cap, cx - 14, cy, "icons", 11, fill=DIM, clickable=False)

    # ---------- block 2 (y=182): one row of six words, targets interleaved with their own near-misses ----------
    row2 = []
    for lab in groups[1]:
        row2.append((lab, True))
        if DISTRACT != "none":
            row2.append((NEAR.get(lab, lab + "s"), False))
    rng.shuffle(row2)
    for i, (lab, is_target) in enumerate(row2):
        x = 40 + i * 156 + rng.randint(-6, 6)
        if is_target:
            word(lab, x, 182, "list", 12)
        else:
            word(lab, x, 182, "list", 12, fill=DIM, clickable=False)

    # ---------- block 3 (y=292): 10pt toolbar strip with two unrelated words on each side ----------
    canvas.create_rectangle(0, 262, 980, 322, fill="#F4F6F9", outline="")
    bar = ([] if DISTRACT == "none" else distract[5:7] + distract[7:9]) + list(groups[2])
    rng.shuffle(bar)
    for i, lab in enumerate(bar):
        x = 50 + i * 140 + rng.randint(-6, 6)
        y = 292 + rng.randint(-2, 2)
        if lab in groups[2]:
            word(lab, x, y, "toolbar10", 10)
        else:
            word(lab, x, y, "toolbar10", 10, fill=DIM, clickable=False)

    # ---------- block 4 (y=402): sentence with inline targets, one near-miss inline as a distractor ----------
    y = 402
    canvas.create_text(40, y, text="Sorting by", fill=INK, anchor="w", font=("Segoe UI", 11))
    word(groups[3][0], 148 + rng.randint(-5, 5), y, "sentence", 11)
    canvas.create_text(240, y, text="keeps the", fill=INK, anchor="w", font=("Segoe UI", 11))
    word(NEAR.get(groups[3][1], "Pinned"), 330, y, "sentence", 11, fill=DIM, clickable=False)
    word(groups[3][1], 430 + rng.randint(-6, 6), y, "sentence", 11)
    canvas.create_text(520, y, text="entry visible or", fill=INK, anchor="w", font=("Segoe UI", 11))
    word(groups[3][2], 690 + rng.randint(-6, 6), y, "sentence", 11)
    canvas.create_text(780, y, text="the view.", fill=INK, anchor="w", font=("Segoe UI", 11))

    def refresh():
        for lab, rid, tid, _b in items:
            sel = lab in CLICKS or (not SEQ and LAST[0] == lab)
            canvas.itemconfigure(rid, fill="#DDEBF7" if sel else ("#F0F5FA" if AFFORD else ""))
            canvas.itemconfigure(tid, fill="#1F6FB2" if sel else INK)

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
        for lab, _rid, tid, _b in items:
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
