"""m2b_app: a SECOND synthetic program, written to a different visual/interaction language (M28).

Why a second program: in m2_app the three "apps" are three skins of one generator (same click path, same
layout code, same widget factory). `apps 1/5` is therefore the honest count, and the only way to test
"does the recipe survive a different program" is a program whose targets are not native widgets at all.

Differences from m2_app (deliberate, and the point of the experiment):
  * targets are drawn on a single tk.Canvas (create_rectangle + create_text) - no Button/Checkbutton/
    Radiobutton/Label widget class is involved, so the pixels come from a different renderer path;
  * hit testing goes through canvas item ids (tag_bind), not widget commands;
  * visual language: dark slate toolbar, amber monospace-ish chips with a left accent bar, alternating
    row insets, and a thin inner frame - a "channel inspector" look, not a form;
  * the selection state is drawn by the app itself (accent fill), so a screenshot after a click differs
    from m2_app's pressed-widget look.

Kept identical on purpose (so a comparison isolates "different program" only):
  * the state-json protocol: {buttons, clicked, seq, clicks, success};
  * the CLI: --seed/--seq/--seq-repeat/--pos/--labelset/--font/--grid/--quiet-header (--widgets and
    --skin are accepted and ignored);
  * window size 1000x520 and the --grid CxR geometry, so the crop box and row pitch are comparable.

Usage: python m2b_app.py <state.json> [--seed 3] [--seq 3] [--grid 4x3] [--labelset second12]
"""
import json
import random
import sys
import tkinter as tk
from pathlib import Path

STATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("m2b_state.json")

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
GRID = ""
if "--grid" in sys.argv:
    GRID = sys.argv[sys.argv.index("--grid") + 1]

LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]
LABELSET = "basic"
if "--labelset" in sys.argv:
    LABELSET = sys.argv[sys.argv.index("--labelset") + 1]
if LABELSET == "confusable":
    LABELS = ["Copy", "Copy All", "Copy Path", "Paste", "Paste Special", "Paste Link",
              "Save", "Save As", "Save All", "Open", "Open Recent", "Open Folder"]
if LABELSET == "fresh12":
    LABELS = ["Bracket", "Cascade", "Dither", "Ember", "Fathom", "Gauge",
              "Hatch", "Ingot", "Jettison", "Kernel", "Lathe", "Mantle"]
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
if LABELSET == "third20":
    LABELS = ["Attach", "Detach", "Lock", "Unlock", "Pin", "Unpin",
              "Sort", "Reverse", "Expand", "Collapse", "Centre", "Rotate",
              "Align", "Distribute", "Snap", "Offset", "Mirror", "Trim",
              "Split", "Join"]

FONT = {"confusable": 11}.get(LABELSET, 12)
if "--font" in sys.argv:
    FONT = int(sys.argv[sys.argv.index("--font") + 1])
KNOWN_LABELSETS = {"basic", "confusable", "wide", "distinct30", "wide30", "second12", "third20", "fresh12"}
if "--labelset" in sys.argv and LABELSET not in KNOWN_LABELSETS:
    raise SystemExit(f"[error] unknown --labelset {LABELSET!r}; known: {sorted(KNOWN_LABELSETS)}")

QUIET_HEADER = "--quiet-header" in sys.argv

# palette: dark slate shell, amber chips (deliberately nothing like m2_app's light backgrounds).
# --palette light switches to a light shell so that "different program" and "different value range" can be
# separated: the existing checkpoints only ever saw light UIs.
PALETTE = "dark"
if "--palette" in sys.argv:
    PALETTE = sys.argv[sys.argv.index("--palette") + 1]
if PALETTE == "light":
    BG = "#F2F5F9"
    PANEL = "#FFFFFF"
    CHIP = "#DDE5EF"
    CHIP_SEL = "#2F6FB3"
    FG = "#1B2430"
    FG_SEL = "#FFFFFF"
    ACCENT = "#2F6FB3"
    FRAME = "#B9C4D2"
else:
    BG = "#1D2228"
    PANEL = "#262D35"
    CHIP = "#323B45"
    CHIP_SEL = "#C9962E"
    FG = "#E8DCC0"
    FG_SEL = "#1D2228"
    ACCENT = "#C9962E"
    FRAME = "#3C4650"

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
    root.title("M2 Task App")          # same title: the runner finds the window by title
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
             f"Channel inspector #{SEED}"
    tk.Label(root, text=header, font=("Segoe UI", 14), bg=BG, fg=FG).pack(pady=6)

    canvas = tk.Canvas(root, width=980, height=440, highlightthickness=0, bg=BG)
    canvas.pack()

    # thin inner frame - part of the program's look, and a cue that the panel is the work area
    canvas.create_rectangle(6, 6, 974, 434, outline=FRAME, width=1)

    if GRID:
        _c, _r = GRID.lower().split("x")
        cols, rows = int(_c), int(_r)
    elif len(LABELS) > 12:
        cols, rows = 5, 4
    elif len(LABELS) > 6:
        cols, rows = 4, 3
    else:
        cols, rows = 3, 2
    cw, ch = 980 // cols, 440 // rows

    cells = [(c * cw, r * ch) for r in range(rows) for c in range(cols)]
    rng.shuffle(cells)

    items = []          # (label, rect_id, text_id)

    def refresh():
        for label, rect, text in items:
            sel = label in CLICKS or (not SEQ and LAST[0] == label)
            canvas.itemconfigure(rect, fill=CHIP_SEL if sel else CHIP,
                                 outline=ACCENT if sel else FRAME)
            canvas.itemconfigure(text, fill=FG_SEL if sel else FG)

    def on_click_for(label):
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

    for i, lab in enumerate(LABELS):
        x0, y0 = cells[i]
        # alternating inset: rows are offset by a quarter cell so the layout is not a plain lattice
        inset = (cw // 4) if (y0 // ch) % 2 else 0
        w, h = cw - 70, 44
        x = x0 + inset + 30 + rng.randint(0, 40)
        y = y0 + ch // 2 - h // 2 + rng.randint(-6, 6)
        rect = canvas.create_rectangle(x, y, x + w, y + h, fill=CHIP, outline=FRAME, width=1)
        canvas.create_rectangle(x, y, x + 4, y + h, fill=ACCENT, outline=ACCENT)   # left accent bar
        text = canvas.create_text(x + w // 2 + 2, y + h // 2, text=lab, fill=FG,
                                  font=("Consolas", FONT))
        canvas.tag_bind(rect, "<Button-1>", lambda _e, l=lab: on_click_for(l))
        canvas.tag_bind(text, "<Button-1>", lambda _e, l=lab: on_click_for(l))
        items.append((lab, rect, text))

    def publish():
        global BUTTONS
        root.update_idletasks()
        cx0, cy0 = canvas.winfo_rootx(), canvas.winfo_rooty()
        BUTTONS = {}
        for lab, rect, _text in items:
            x1, y1, x2, y2 = canvas.coords(rect)
            BUTTONS[lab] = [int(cx0 + (x1 + x2) / 2), int(cy0 + (y1 + y2) / 2)]
        write(LAST[0], OK[0])

    def tick():
        publish()
        root.after(1200, tick)

    root.after(700, tick)
    root.mainloop()


if __name__ == "__main__":
    main()
