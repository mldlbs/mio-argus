"""M1-d 数据合成：把"标签可见"的配对合到一起（训练用）。

来源：
  1. m1b（216 清单的 QPushButton）：314 对，图像 1536×864 全屏
  2. fanout（QGIS 菜单栏 + 下拉菜单）：约 133 对，图像 2560×1440 全屏
  3. notepad 示范（真实指令，菜单项文字可见）：约 90 对

输出：artifacts/computer_use_inloop/m1d/demo.json（app=vis）
用法：python experiments/computer_use/build_visible_label_dataset.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/computer_use_inloop/m1d"


def load(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:                                        # noqa: BLE001
        return []


def main():
    rows = []

    # 1) 清单 QPushButton
    for r in load(ROOT / "artifacts/computer_use_inloop/m1b/demo.json"):
        d = dict(r)
        d["meta"] = dict(d.get("meta") or {})
        d["meta"]["app"] = "vis"
        d["meta"]["src"] = "manifest_qpushbutton"
        rows.append(d)

    # 2) fanout 菜单（只要 menubar / menu_*，不要 main_controls）
    fan = sorted((ROOT / "artifacts/computer_use_inloop/fanout").glob("*/demo.json"))
    if fan:
        for r in load(fan[-1]):
            g = (r.get("meta") or {}).get("group", "")
            if g == "main_controls":
                continue
            d = dict(r)
            d["meta"] = dict(d.get("meta") or {})
            d["meta"]["app"] = "vis"
            d["meta"]["src"] = "fanout_menu"
            d["meta"]["task"] = f"fan_{g}"
            rows.append(d)

    # 3) notepad 示范（真实指令；只取含引号文本的菜单/按钮类）
    for f in sorted((ROOT / "artifacts/computer_use_inloop").rglob("demo*.json")):
        parts = set(f.parts)
        if parts & {"m1a", "m1b", "m1d", "fanout", "pairs_p8"}:
            continue
        for r in load(f):
            ins = (r.get("instruction") or "")
            p = r.get("params") or {}
            if "'" not in ins or "x" not in p:
                continue
            d = dict(r)
            d["meta"] = dict(d.get("meta") or {})
            d["meta"]["app"] = "vis"
            d["meta"]["src"] = "notepad"
            # 与 train_inloop 一致：task = id 冒号前那段（保证与 m1b 同 task 名，切分不串味）
            d["meta"]["task"] = str(r.get("id", "")).split(":")[0] or f"np_{Path(f).parent.name}"
            d["screen"] = r.get("screen") or [2560, 1440]
            rows.append(d)

    # 统一 id：task 放在冒号前（train_inloop 用 id.split(':')[0] 当 task）
    for i, r in enumerate(rows):
        task = (r.get("meta") or {}).get("task", "x")
        r["id"] = f"{task}:{i:05d}"

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "demo.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")

    src = Counter((r["meta"] or {}).get("src") for r in rows)
    tasks = Counter((r["meta"] or {}).get("task") for r in rows)
    print(f"[out] {OUT / 'demo.json'}  rows={len(rows)}")
    print("来源:", dict(src))
    print("task 数:", len(tasks), "| top:", tasks.most_common(6))
    return 0


if __name__ == "__main__":
    sys.exit(main())
