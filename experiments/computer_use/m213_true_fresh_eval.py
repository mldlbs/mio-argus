"""M213 (corrected): truly fresh 55-row QGIS evaluation + same-set 8B 4-bit baseline.

Prereg: results/paper/M213_PREREG.md (v1.1 corrected; M212 63-row set was found to overlap
audit images after Path.resolve because of relative/absolute path formats).

Fresh set: all qgis/*/demo.json click rows with non-empty target_rect whose screenshot
resolved path is not in m1d_train / audit_manifest / m1d_val_frozen -> 55 rows / 55 images.
Student: retrain M212 final three heads on the fixed old 1318 rows, evaluate on fresh 55.
8B: cached Qwen3-VL-8B-Instruct 4-bit via slow_arm_server.py on the same 55 rows.
"""
import gc
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402

import m208_pointer_distill as M8  # noqa: E402
import m211_calibrated_blend as M11  # noqa: E402

ART = ROOT / "artifacts/computer_use_inloop"
PRED = ART / "audit_predictions"
F_FULL = ART / "m208_full_feats.npy"
F_CROP256 = ART / "m209_crop256_train.npy"
F_CROP512 = ART / "m210_crop512_train.npy"
OUT = ROOT / "results/computer_use/m213_true_fresh_eval.json"
SERVER = ROOT / "experiments/computer_use/slow_arm_server.py"
PT_DIM = 128


def norm(p):
    p = Path(p)
    if not p.is_absolute():
        p = ROOT / p
    return str(p.resolve()).lower()


def crop_sz(img, cx, cy, size):
    W, H = img.size
    half = size // 2
    x0 = max(0, min(W - 1, int(cx) - half))
    y0 = max(0, min(H - 1, int(cy) - half))
    x1 = min(W, x0 + size)
    y1 = min(H, y0 + size)
    x0 = max(0, x1 - size)
    y0 = max(0, y1 - size)
    return img.crop((x0, y0, x1, y1)), (x0, y0, x1 - x0, y1 - y0)


def load_fresh():
    aud = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))["rows"]
    tr = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    va = json.load(open(ROOT / "results/computer_use/m1d_val_frozen.json", encoding="utf-8"))
    used = {norm(r["image"]) for r in aud} | {norm(r["screenshot"]) for r in tr} | {norm(r["screenshot"]) for r in va}
    out = []
    for p in sorted((ART / "qgis").glob("*/demo.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for r in d:
            if r.get("action") != "click" or not r.get("target_rect") or not r.get("screenshot"):
                continue
            sp = Path(r["screenshot"])
            sp = sp if sp.is_absolute() else ROOT / sp
            if not sp.exists() or norm(sp) in used:
                continue
            out.append({"id": r["id"], "chain": p.parent.name, "path": str(sp),
                        "instr": r["instruction"], "target_rect": r["target_rect"],
                        "screen": r["screen"]})
    return out


def read_proto(proc):
    while True:
        line = proc.stdout.readline()
        if not line:
            return None
        if line.startswith("@@"):
            return json.loads(line[2:])


def main():
    t_all = time.time()
    fresh = load_fresh()
    assert len(fresh) == 55, len(fresh)
    print(f"[fresh] n={len(fresh)} unique_imgs={len({r['path'] for r in fresh})} chains={len({r['chain'] for r in fresh})}", flush=True)

    # training data / rel arrays exactly as M211/M212
    man = json.load(open(ART / "audit_manifest.json", encoding="utf-8"))
    a1 = {r["id"]: r for r in json.load(open(PRED / "layered_A1.json", encoding="utf-8"))["rows"]}
    a3 = {r["id"]: r for r in json.load(open(PRED / "layered_A3u1024.json", encoding="utf-8"))["rows"]}
    audit = []
    for r in man["rows"]:
        pa, pb = a1.get(r["id"], {}), a3.get(r["id"], {})
        if pa.get("px") is None or pb.get("px") is None:
            continue
        W, H = r["image_size"]
        L, T0, R, B = r["rect_img"]
        audit.append({"id": r["id"], "image": r["image"], "instr": r["instruction"], "W": W, "H": H,
                      "center": [(L + R) / 2.0, (T0 + B) / 2.0], "a1_px": [float(v) for v in pa["px"]]})
    m1d = json.load(open(ROOT / "results/computer_use/m1d_train.json", encoding="utf-8"))
    gt = []
    for r in m1d:
        p = r["params"]
        path = Path(r["screenshot"])
        if not path.exists():
            continue
        W, H = Image.open(path).size
        sw, sh = r["screen"][:2]
        gt.append({"id": r["id"], "image": str(path), "instr": r["instruction"], "W": W, "H": H,
                   "gt_px": [p["x"] * W / sw, p["y"] * H / sh]})
    assert len(audit) == 216 and len(gt) == 1102
    print("[train] audit=216 gt=1102 (fixed old rows only)", flush=True)

    def make_specs(lim):
        rng = np.random.RandomState(20261216)
        sp = []
        for r in audit:
            off = rng.uniform(-lim, lim, size=2)
            sp.append((r["image"], r["center"][0] + off[0], r["center"][1] + off[1], r["center"]))
        for r in gt:
            off = rng.uniform(-lim, lim, size=2)
            sp.append((r["image"], r["gt_px"][0] + off[0], r["gt_px"][1] + off[1], r["gt_px"]))
        return sp

    def relize(specs, size):
        out = []
        for path, cx, cy, tgt in specs:
            im = Image.open(path)
            W, H = im.size
            x0, y0, w, h = crop_sz(im, cx, cy, size)[1]
            out.append(((tgt[0] - x0) / w, (tgt[1] - y0) / h))
        return np.array(out, dtype=np.float32)

    rel256 = relize(make_specs(100.0), 256)
    rel512 = relize(make_specs(200.0), 512)
    w256, w512 = M11.sample_weight(rel256), M11.sample_weight(rel512)

    uniq = {r["instr"] for r in audit} | {r["instr"] for r in gt} | {r["instr"] for r in fresh}
    txt = M8.instr_embed(uniq)
    audit_txt = np.stack([txt[r["instr"]] for r in audit])
    gt_txt = np.stack([txt[r["instr"]] for r in gt])
    fresh_txt = np.stack([txt[r["instr"]] for r in fresh])
    txt_all = np.concatenate([audit_txt, gt_txt], axis=0)
    y_coarse = np.concatenate([
        np.array([[r["a1_px"][0] / r["W"], r["a1_px"][1] / r["H"]] for r in audit], dtype=np.float32),
        np.array([[r["gt_px"][0] / r["W"], r["gt_px"][1] / r["H"]] for r in gt], dtype=np.float32)], axis=0)

    f_full = np.load(F_FULL, mmap_mode="r")
    f_256 = np.load(F_CROP256, mmap_mode="r")
    f_512 = np.load(F_CROP512, mmap_mode="r")
    t0 = time.time()
    tok = np.stack([np.asarray(f_full[i], dtype=np.float16) for i in range(1318)], 0).astype(np.float32)
    coarse = M8.train_pointer(tok, txt_all, y_coarse)
    del tok
    tok = np.stack([np.asarray(f_256[i], dtype=np.float16) for i in range(1318)], 0).astype(np.float32)
    m256 = M11.train_pointer_weighted(tok, txt_all, rel256, w256)
    del tok
    tok = np.stack([np.asarray(f_512[i], dtype=np.float16) for i in range(1318)], 0).astype(np.float32)
    m512 = M11.train_pointer_weighted(tok, txt_all, rel512, w512)
    del tok
    print(f"[train] 3 heads on old 1318 rows in {time.time() - t0:.1f}s", flush=True)

    flor = AutoModelForCausalLM.from_pretrained(M8.P_FLOR, trust_remote_code=True,
                                                torch_dtype=torch.float16).to("cuda").eval()
    proc = AutoProcessor.from_pretrained(M8.P_FLOR, trust_remote_code=True)
    Rproj = np.random.RandomState(20261216).normal(0.0, 1.0 / math.sqrt(768.0), size=(768, PT_DIM)).astype(np.float32)
    Rproj_t = torch.from_numpy(Rproj).cuda()

    def encode_imgs(ims, batch=16):
        outs = []
        for i in range(0, len(ims), batch):
            x = proc(images=ims[i:i + batch], return_tensors="pt")["pixel_values"].half().to("cuda")
            with torch.no_grad():
                f = flor._encode_image(x)[:, 1:, :].float() @ Rproj_t
            outs.append(f.half().cpu().numpy())
        return np.concatenate(outs, axis=0)

    imgs = [Image.open(r["path"]).convert("RGB") for r in fresh]
    tfull = encode_imgs(imgs)
    cp = M8.pred_pointer(coarse, tfull.astype(np.float32), fresh_txt)
    crops256, crops512, boxes256, boxes512 = [], [], [], []
    for r, im, p in zip(fresh, imgs, cp):
        W, H = im.size
        c2, b2 = crop_sz(im, p[0] * W, p[1] * H, 256)
        c5, b5 = crop_sz(im, p[0] * W, p[1] * H, 512)
        crops256.append(c2); crops512.append(c5); boxes256.append(b2); boxes512.append(b5)
    c256 = M8.pred_pointer(m256, encode_imgs(crops256).astype(np.float32), fresh_txt)
    c512 = M8.pred_pointer(m512, encode_imgs(crops512).astype(np.float32), fresh_txt)

    for i, r in enumerate(fresh):
        im = imgs[i]; W, H = im.size
        sw, sh = r["screen"][:2]
        L, T0, R, B = r["target_rect"]
        r["rect_img"] = [L * W / sw, T0 * H / sh, R * W / sw, B * H / sh]
        def mp(rel, box):
            x0, y0, w, h = box
            return [float(x0 + rel[0] * w), float(y0 + rel[1] * h)]
        pco = [float(cp[i, 0] * W), float(cp[i, 1] * H)]
        p2 = mp(c256[i], boxes256[i]); p5 = mp(c512[i], boxes512[i])
        pb = [0.75 * p2[0] + 0.25 * p5[0], 0.75 * p2[1] + 0.25 * p5[1]]
        r["student"] = {"coarse": pco, "p256": p2, "p512": p5, "blend": pb}

    def hit(pt, r):
        L, T0, R, B = r["rect_img"]
        return bool(L <= pt[0] <= R and T0 <= pt[1] <= B)

    for r in fresh:
        st = r["student"]
        st["coarse_hit"] = hit(st["coarse"], r)
        st["hit256"] = hit(st["p256"], r)
        st["hit512"] = hit(st["p512"], r)
        st["hit_blend"] = hit(st["blend"], r)

    # free VRAM before 8B
    del flor, proc, Rproj_t
    gc.collect()
    torch.cuda.empty_cache()
    print("[8b] starting slow_arm_server...", flush=True)
    env = dict(os.environ, TRANSFORMERS_OFFLINE="1", PYTHONIOENCODING="utf-8")
    p8 = subprocess.Popen(["python", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1,
                          cwd=str(ROOT), env=env)
    t_load = time.time()
    ready = read_proto(p8)
    print(f"[8b] ready={ready} load_s={time.time() - t_load:.0f}", flush=True)
    if not ready or not ready.get("ready"):
        OUT.write_text(json.dumps({"status": "student_only_8b_blocked", "ready": ready}, ensure_ascii=False, indent=1), encoding="utf-8")
        return 2
    per_row = []
    for i, r in enumerate(fresh):
        W = imgs[i].size[0]; H = imgs[i].size[1]
        p8.stdin.write(json.dumps({"image": r["path"], "instruction": r["instr"], "side": 0}) + "\n")
        p8.stdin.flush()
        t0 = time.time()
        d = read_proto(p8)
        if not d or "error" in d or "x" not in d:
            b = {"px": None, "py": None, "hit": False, "err_px": None,
                 "error": (d or {}).get("error", "no reply"), "latency_ms": round((time.time() - t0) * 1000, 1)}
        else:
            px, py = d["x"] / 1000.0 * W, d["y"] / 1000.0 * H
            L, T0, R, B = r["rect_img"]
            cx, cy = (L + R) / 2.0, (T0 + B) / 2.0
            b = {"px": round(px, 1), "py": round(py, 1), "hit": hit([px, py], r),
                 "err_px": round(math.hypot(px - cx, py - cy), 1),
                 "latency_ms": round(float(d.get("ms", (time.time() - t0) * 1000)), 1)}
        r["8b"] = b
        per_row.append({"id": r["id"], "instruction": r["instr"], "target_rect": [round(v, 1) for v in r["rect_img"]],
                        "student": r["student"], "8b": b})
        if (i + 1) % 10 == 0:
            sh = sum(1 for x in per_row if x["student"]["hit_blend"])
            bh = sum(1 for x in per_row if x["8b"]["hit"])
            print(f"[{i+1}/55] student={sh} 8b={bh}", flush=True)
    try:
        p8.stdin.write(json.dumps({"stop": True}) + "\n"); p8.stdin.flush()
    except Exception:
        pass
    time.sleep(0.5); p8.terminate()

    n = len(fresh)
    def srate(k):
        return round(sum(1 for r in fresh if r["student"][k]) / n, 4)
    s_ov = {"n": n, "coarse_hit": srate("coarse_hit"), "hit256": srate("hit256"),
            "hit512": srate("hit512"), "hit_blend": srate("hit_blend"),
            "hit_any": round(sum(1 for r in fresh if r["student"]["hit256"] or r["student"]["hit512"]) / n, 4)}
    b_hits = sum(1 for r in fresh if r["8b"]["hit"])
    errs = sorted(r["8b"]["err_px"] for r in fresh if r["8b"].get("err_px") is not None)
    lats = sorted(r["8b"]["latency_ms"] for r in fresh)
    b_ov = {"n": n, "hits": b_hits, "hit_rate": round(b_hits / n, 4),
            "median_err_px": round(errs[len(errs) // 2], 1) if errs else None,
            "median_latency_ms": round(lats[len(lats) // 2], 1) if lats else None,
            "parse_errors": sum(1 for r in fresh if r["8b"]["px"] is None)}
    comp = {"both": 0, "student_only": 0, "8b_only": 0, "neither": 0}
    for r in fresh:
        s, b = bool(r["student"]["hit_blend"]), bool(r["8b"]["hit"])
        comp["both" if s and b else "student_only" if s else "8b_only" if b else "neither"] += 1
    res = {"status": "ok", "meta": {"fresh_rows": n, "unique_images": len({r["path"] for r in fresh}),
                                     "chains": sorted({r["chain"] for r in fresh}),
                                     "instructions": {},
                                     "load8b_s": round(time.time() - t_load, 1),
                                     "total_seconds": round(time.time() - t_all, 1)},
           "student": s_ov, "baseline_8b_4bit": b_ov, "comparison": comp,
           "student_pass_ge_40": bool(s_ov["hit_blend"] >= 0.40),
           "student_partial_30_40": bool(0.30 <= s_ov["hit_blend"] < 0.40),
           "student_fail_lt_30": bool(s_ov["hit_blend"] < 0.30),
           "student_beats_8b_same_set": bool(s_ov["hit_blend"] > b_ov["hit_rate"]),
           "per_row": per_row}
    import collections
    res["meta"]["instructions"] = dict(collections.Counter(r["instr"] for r in fresh))
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[student]", s_ov, flush=True)
    print("[8b]", b_ov, "comp", comp, flush=True)
    print("[verdict] pass>=40", res["student_pass_ge_40"], "partial", res["student_partial_30_40"],
          "fail", res["student_fail_lt_30"], "student>8b", res["student_beats_8b_same_set"], flush=True)
    print(f"[out] {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
