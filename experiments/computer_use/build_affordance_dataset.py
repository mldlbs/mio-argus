"""把 216 清单的 affordances 变成"同屏多目标"训练数据（M1-a）。

每个屏幕 → 多个 (instruction, target) 对；按 task 切分，留出一个 task 做评测。
输出 DemoSample v2 兼容的 demo.json（app=aff），供 train_inloop 直接读。

用法：
    python experiments/computer_use/build_affordance_dataset.py
输出：
    artifacts/computer_use_inloop/m1a/demo.json
    results/computer_use/m1a_split.json
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT / "artifacts/computer_use_inloop/audit_manifest.json"
OUT = ROOT / "artifacts/computer_use_inloop/m1a"

ROLE = {
    "QToolButton": "button", "QPushButton": "button", "QComboBox": "combobox",
    "QTreeWidget": "treeitem", "QTreeView": "treeitem", "QMenu": "menuitem",
    "QAction": "menuitem", "QLineEdit": "edit", "QSpinBox": "spinbox",
    "QgsDoubleSpinBox": "spinbox", "QDockWidgetTitleButton": "button",
    "QCheckBox": "checkbox", "QRadioButton": "radio", "QTabBar": "tab",
    "QListView": "listitem", "QTableView": "cell", "QgsCollapsibleGroupBox": "group",
}
# 文本大概率可见的类型（其余作为噪音子集，先只保留这些）
TEXTY = {
    "QMenu": "menuitem", "QAction": "menuitem", "QTreeWidget": "treeitem",
    "QTreeView": "treeitem", "QPushButton": "button", "QCheckBox": "checkbox",
    "QRadioButton": "radio", "QComboBox": "combobox", "QLineEdit": "edit",
}


def usable(a, texty_only):
    t = (a.get("text") or "").strip()
    if not t or len(t) > 40:
        return False
    cls = a.get("cls") or ""
    if texty_only and cls not in TEXTY:
        return False
    x, y, w, h = a["rect"]
    if not (10 <= w <= 600 and 8 <= h <= 200):
        return False
    if x < 0 or y < 0 or x + w > 2560 or y + h > 1440:
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--texty-only", action="store_true", default=True)
    ap.add_argument("--holdout-task", default="w27_r01")
    ap.add_argument("--only-classes", default="",
                    help="逗号分隔的 cls 白名单（例如 QPushButton），空表示不限制")
    ap.add_argument("--out-dir", default=str(OUT))
    args = ap.parse_args()

    man = json.loads(MAN.read_text(encoding="utf-8"))
    allowed = {c.strip() for c in args.only_classes.split(",") if c.strip()}
    rows = man["rows"]
    tasks = sorted({r["task"] for r in rows})
    print(f"清单 {len(rows)} 行，tasks={tasks}")

    out_rows, per_task = [], Counter()
    for r in rows:
        task = r["task"]
        W, H = r["screen"]
        for a in (r.get("affordances") or []):
            if allowed and (a.get("cls") or "") not in allowed:
                continue
            if not usable(a, args.texty_only):
                continue
            t = a["text"].strip()
            role = ROLE.get(a.get("cls") or "", "control")
            x, y, w, h = a["rect"]
            out_rows.append({
                "id": f"{r['id']}#{len(out_rows)}",
                "screenshot": r["image"],
                "instruction": f"Click the '{t}' {role}",
                "action": "click",
                "params": {"x": int(x + w / 2), "y": int(y + h / 2)},
                "screen": [W, H],
                "meta": {"app": "aff", "group": r["id"], "task": task,
                         "cls": a.get("cls"), "rect": a["rect"]},
            })
            per_task[task] += 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "demo.json").write_text(json.dumps(out_rows, ensure_ascii=False), encoding="utf-8")

    split = {"holdout_task": args.holdout_task, "tasks": tasks,
             "pairs_per_task": dict(per_task), "total": len(out_rows),
             "texty_only": args.texty_only}
    sp = ROOT / "results/computer_use/m1a_split.json"
    sp.write_text(json.dumps(split, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"[out] {out_dir / 'demo.json'}  pairs={len(out_rows)}")
    print("每 task 对数:", dict(per_task))
    print(f"[out] {sp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
