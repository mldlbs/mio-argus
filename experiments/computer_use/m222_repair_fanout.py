"""M222: repair M217 fanout images (replace 2 black shots with valid live capture,
copy 12 valid menu shots) into fanout_v2 while preserving exact 175-row set;
also generate 1536x864 downscaled copies and scaled rects for M223 8B baseline.

Prereg: results/paper/M222_PREREG.md
"""
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))

import numpy as np  # noqa: E402
from PIL import Image, ImageGrab  # noqa: E402
import pyautogui  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
OLD_DIR = ART / "fanout/20261216_214101"
OLD_DEMO = OLD_DIR / "demo.json"
V2_ROOT = ART / "fanout_v2"
OUT = ROOT / "results/computer_use/m222_fanout_v2.json"
SCALE = 0.6


def img_stats(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, dtype=np.float32)
    mean = float(a.mean())
    std = float(a.std())
    nonbg = float((a < 250).mean())
    return {"path": str(path), "size": list(im.size), "mean": round(mean, 2),
            "std": round(std, 2), "nonbg_frac": round(nonbg, 4),
            "valid": bool(mean > 1.0 and std > 1.0 and mean < 254.0 and nonbg > 0.002)}


def capture_valid(path, attempts=10):
    path.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for i in range(attempts):
        try:
            im = ImageGrab.grab(all_screens=False).convert("RGB")
        except Exception as e:
            print(f"[cap] ImageGrab error {e}", flush=True)
            im = None
        if im is not None:
            a = np.asarray(im, dtype=np.float32)
            st = {"size": list(im.size), "mean": float(a.mean()), "std": float(a.std()),
                  "nonbg_frac": float((a < 250).mean())}
            print(f"[cap] try {i+1} size={st['size']} mean={st['mean']:.2f} std={st['std']:.2f}", flush=True)
            if st["mean"] > 1.0 and st["std"] > 1.0 and st["mean"] < 254.0 and st["nonbg_frac"] > 0.002:
                im.save(path)
                return img_stats(path)
            last = st
        time.sleep(0.5)
    # fallback pyautogui
    for i in range(5):
        try:
            im = pyautogui.screenshot().convert("RGB")
            a = np.asarray(im, dtype=np.float32)
            st = {"size": list(im.size), "mean": float(a.mean()), "std": float(a.std()),
                  "nonbg_frac": float((a < 250).mean())}
            print(f"[cap-pyag] try {i+1} mean={st['mean']:.2f} std={st['std']:.2f}", flush=True)
            if st["mean"] > 1.0 and st["std"] > 1.0 and st["mean"] < 254.0 and st["nonbg_frac"] > 0.002:
                im.save(path)
                return img_stats(path)
        except Exception as e:
            print(f"[cap-pyag] error {e}", flush=True)
        time.sleep(0.5)
    raise RuntimeError(f"failed to capture valid screenshot at {path}; last={last}")


def norm_path(p):
    p = Path(p)
    if not p.is_absolute():
        p = ROOT / p
    return str(p.resolve()).lower()


def main():
    t0 = time.time()
    ts = time.strftime("%Y%m%d_%H%M%S")
    v2 = V2_ROOT / ts
    shots = v2 / "shots"
    shots1536 = v2 / "shots_1536"
    shots.mkdir(parents=True, exist_ok=True)
    shots1536.mkdir(parents=True, exist_ok=True)
    print(f"[outdir] {v2}", flush=True)

    # close menus/dialogs safely and focus QGIS
    try:
        from client import call
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.5)
    try:
        from pywinauto import Desktop
        for w in Desktop(backend="uia").windows(visible_only=True):
            try:
                if "QGIS" in (w.window_text() or "") and w.is_visible():
                    w.set_focus()
                    break
            except Exception:
                continue
    except Exception as e:
        print("[warn] focus", e, flush=True)
    time.sleep(0.8)

    # capture new main screen -> menubar.png and main.png
    new_main = shots / "menubar.png"
    st_main = capture_valid(new_main)
    shutil.copy2(new_main, shots / "main.png")
    st_main2 = img_stats(shots / "main.png")
    print("[new main valid]", st_main, flush=True)

    # copy 12 valid menu shots
    old_shots = sorted((OLD_DIR / "shots").glob("*.png"))
    stats = {}
    for p in old_shots:
        if p.name in ("menubar.png", "main.png"):
            continue
        if p.name.startswith("menu_"):
            dst = shots / p.name
            shutil.copy2(p, dst)
            stats[p.name] = img_stats(dst)
    stats["menubar.png"] = st_main
    stats["main.png"] = st_main2
    print("[copied old menu shots]", len([k for k in stats if k.startswith("menu_")]), flush=True)

    # 1536x864 copies for all 14 images
    st1536 = {}
    for name in sorted(stats):
        src = shots / name
        dst = shots1536 / name
        im = Image.open(src).convert("RGB").resize((1536, 864), Image.LANCZOS)
        im.save(dst)
        st1536[name] = img_stats(dst)

    # build v2 demo rows preserving exact old fields/geometry/labels
    old_rows = json.load(open(OLD_DEMO, encoding="utf-8"))
    new_rows = []
    for r in old_rows:
        q = json.loads(json.dumps(r))
        op = Path(r["screenshot"])
        name = op.name
        q["screenshot"] = str((shots / name).resolve())
        q["screenshot_1536"] = str((shots1536 / name).resolve())
        L, T, R, B = r["meta"]["rect"]
        q["rect_1536"] = [round(L * SCALE, 3), round(T * SCALE, 3),
                          round(R * SCALE, 3), round(B * SCALE, 3)]
        new_rows.append(q)
    demo_v2 = v2 / "demo.json"
    demo_v2.write_text(json.dumps(new_rows, ensure_ascii=False, indent=1), encoding="utf-8")

    # validations
    def sig(rows):
        out = {}
        for r in rows:
            m = r.get("meta") or {}
            out[r["id"]] = (r.get("instruction"), r.get("action"),
                            tuple(round(float(v), 3) for v in [r["params"]["x"], r["params"]["y"]]),
                            tuple(r.get("screen") or []),
                            tuple(round(float(v), 3) for v in m.get("rect") or []),
                            m.get("group"))
        return out

    s_old, s_new = sig(old_rows), sig(new_rows)
    row_set_equal = (s_old == s_new)
    n_images_valid = sum(1 for s in stats.values() if s["valid"])
    n_1536_valid = sum(1 for s in st1536.values() if s["valid"])
    n_rows = len(new_rows)
    # path overlap with all old data (excluding new v2)
    old_paths = set()
    for r in old_rows:
        old_paths.add(norm_path(r["screenshot"]))
    for amfn in [ART / "audit_manifest.json"]:
        if amfn.exists():
            for r in json.load(open(amfn, encoding="utf-8"))["rows"]:
                old_paths.add(norm_path(r["image"]))
    for fn in ["results/computer_use/m1d_train.json", "results/computer_use/m1d_val_frozen.json"]:
        fp = ROOT / fn
        if fp.exists():
            for r in json.load(open(fp, encoding="utf-8")):
                old_paths.add(norm_path(r["screenshot"]))
    for dp in (ART / "qgis").glob("*/demo.json"):
        for r in json.load(open(dp, encoding="utf-8")):
            if r.get("screenshot"):
                old_paths.add(norm_path(r["screenshot"]))
    for dp in (ART / "fanout").glob("*/demo.json"):
        for r in json.load(open(dp, encoding="utf-8")):
            if r.get("screenshot"):
                old_paths.add(norm_path(r["screenshot"]))
    v2_paths = set()
    for r in new_rows:
        v2_paths.add(norm_path(r["screenshot"]))
        v2_paths.add(norm_path(r["screenshot_1536"]))
    path_overlap = len(old_paths & v2_paths)
    # pixel duplicate vs old M217 images (expected 12 copied menu shots)
    old_hashes = {hashlib.sha256((OLD_DIR / "shots" / p.name).read_bytes()).hexdigest(): p.name
                  for p in (OLD_DIR / "shots").glob("*.png")}
    dup_vs_m217 = []
    for p in sorted(shots.glob("*.png")):
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h in old_hashes:
            dup_vs_m217.append([p.name, old_hashes[h]])

    rect1536_ok = True
    for r in new_rows:
        L, T, R, B = r["rect_1536"]
        if not (0 <= L < R <= 1536 and 0 <= T < B <= 864):
            rect1536_ok = False
    pass_ = bool(n_rows == 175 and row_set_equal and n_images_valid == 14 and n_1536_valid == 14
                 and path_overlap == 0 and rect1536_ok)
    manifest = {
        "ts": ts, "source_fanout": str(OLD_DIR), "v2_dir": str(v2),
        "demo_json": str(demo_v2), "n_rows": n_rows, "n_images": len(stats),
        "row_set_equal_to_m217": row_set_equal,
        "images_valid": n_images_valid, "images_1536_valid": n_1536_valid,
        "path_overlap_with_old_data": path_overlap, "rect_1536_ok": rect1536_ok,
        "pixel_duplicates_vs_m217_shots": dup_vs_m217,
        "stats_2560": stats, "stats_1536": st1536,
        "seconds": round(time.time() - t0, 1), "pass": pass_,
    }
    (v2 / "v2_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {"status": "ok" if pass_ else "fail", "pass": pass_, **manifest}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[check] rows={n_rows} row_set_equal={row_set_equal} imgs_valid={n_images_valid}/14 "
          f"1536_valid={n_1536_valid}/14 path_overlap={path_overlap} rect1536_ok={rect1536_ok} "
          f"pixel_dup_vs_m217={len(dup_vs_m217)}", flush=True)
    print(f"[verdict] pass={pass_} seconds={res['seconds']} demo={demo_v2}", flush=True)
    return 0 if pass_ else 3


if __name__ == "__main__":
    sys.exit(main())
