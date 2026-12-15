"""M2-s: fine-tune Florence-2-base (232M) on the Tk click pairs, then score held-out layouts.

Prereg: results/paper/M2S_PREREG.md  (>=6/12 feasible, <=2/12 infeasible -> 10^9 is the floor)
Run inside artifacts/audit_env (transformers 4.51.3) with the timm stub on PYTHONPATH:

    $env:PYTHONPATH='<timm_stub>'
    artifacts\\audit_env\\Scripts\\python.exe experiments/computer_use/finetune_florence_tk.py --mode train

Modes: build | train | eval | all
"""
import argparse
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL = "microsoft/Florence-2-base"
TASK = "<CAPTION_TO_PHRASE_GROUNDING>"
BIN = 1000
CROP = None          # (x, y, w, h) in SCREEN coords; set by --crop "120,120,1000,520"
TASK_CROP = {}       # task -> (x, y, w, h) in SCREEN coords; set by --crop-per-task
SHOT_CROP = {}       # screenshot -> (x, y, w, h); set by --crop-follow (one crop per capture)
CROP_JITTER = 0      # pixels of random crop-origin jitter during TRAINING (0 = off)
DATA = ROOT / "artifacts/computer_use_inloop/tk_layouts/demo.json"
SPLITS = ROOT / "results/computer_use/m2i_splits.json"
WORK = ROOT / "artifacts/computer_use_inloop/florence_tk"
CKPT = WORK / "student.pth"
RESULT = ROOT / "results/computer_use/m2s_florence.json"

DATASETS = {
    # name: (train json, split/val json, unused, work dir, result json)
    "tk": (DATA, ROOT / "results/computer_use/m2i_splits.json", None, WORK, RESULT),
    "tk_hard": (ROOT / "artifacts/computer_use_inloop/tk_hard/demo.json",
                ROOT / "results/computer_use/m2w_splits.json",
                None,
                ROOT / "artifacts/computer_use_inloop/florence_tk_hard",
                ROOT / "results/computer_use/m3c_florence_hard.json"),
    "tk_wide2": (ROOT / "artifacts/computer_use_inloop/tk_wide2/demo.json",
                 ROOT / "results/computer_use/tk_wide2_splits.json", None,
                 ROOT / "artifacts/computer_use_inloop/florence_tk_wide2",
                 ROOT / "results/computer_use/m77_wide2.json"),
    "eval_wide2": (ROOT / "artifacts/computer_use_inloop/eval_wide2/demo.json",
                   ROOT / "results/computer_use/eval_wide2_splits.json", None,
                   ROOT / "artifacts/computer_use_inloop/florence_eval_wide2",
                   ROOT / "results/computer_use/m77_eval_wide2.json"),
    "tk_wide": (
        ROOT / "artifacts/computer_use_inloop/tk_wide/demo_merged.json"
        if (ROOT / "artifacts/computer_use_inloop/tk_wide/demo_merged.json").exists()
        else ROOT / "artifacts/computer_use_inloop/tk_wide/demo.json",
        ROOT / "results/computer_use/m3k_splits.json"
        if (ROOT / "results/computer_use/m3k_splits.json").exists()
        else ROOT / "results/computer_use/m3j_splits.json",
        None,
        ROOT / "artifacts/computer_use_inloop/florence_tk_wide_m"
        if (ROOT / "artifacts/computer_use_inloop/tk_wide/demo_merged.json").exists()
        else ROOT / "artifacts/computer_use_inloop/florence_tk_wide",
        ROOT / "results/computer_use/m3k_florence.json"),
    "tk_distinct2": (ROOT / "artifacts/computer_use_inloop/tk_distinct2/demo.json",
                    ROOT / "results/computer_use/tk_distinct2_splits.json", None,
                    ROOT / "artifacts/computer_use_inloop/florence_tk_distinct2",
                    ROOT / "results/computer_use/m62_tk_distinct2.json"),
    "eval_distinct2": (ROOT / "artifacts/computer_use_inloop/eval_distinct2/demo.json",
                      ROOT / "results/computer_use/eval_distinct2_splits.json", None,
                      ROOT / "artifacts/computer_use_inloop/florence_eval_distinct2",
                      ROOT / "results/computer_use/m62_eval_distinct2.json"),
    "tk_distinct_all": (ROOT / "artifacts/computer_use_inloop/tk_distinct/demo.json",
                        ROOT / "results/computer_use/tk_distinct_all_splits.json", None,
                        ROOT / "artifacts/computer_use_inloop/florence_tk_distinct_all",
                        ROOT / "results/computer_use/tk_distinct_all_eval.json"),
    "tk_distinct_unclip": (ROOT / "artifacts/computer_use_inloop/tk_distinct_unclip/demo.json",
                            ROOT / "results/computer_use/tk_distinct_unclip_splits.json", None,
                            ROOT / "artifacts/computer_use_inloop/florence_tk_distinct_unclip",
                            ROOT / "results/computer_use/m80_unclip.json"),
    "tk_distinct": (ROOT / "artifacts/computer_use_inloop/tk_distinct/demo.json",
                    ROOT / "results/computer_use/m3r_splits.json",
                    None,
                    ROOT / "artifacts/computer_use_inloop/florence_tk_distinct",
                    ROOT / "results/computer_use/m3r_florence.json"),
    "tk_third20": (ROOT / "artifacts/computer_use_inloop/tk_third20/demo.json",
                   ROOT / "results/computer_use/tk_third20_splits.json", None,
                   ROOT / "artifacts/computer_use_inloop/florence_tk_third20",
                   ROOT / "results/computer_use/m25_third20.json"),
    "eval_third20": (ROOT / "artifacts/computer_use_inloop/eval_third20/demo.json",
                     ROOT / "results/computer_use/eval_third20_splits.json", None,
                     ROOT / "artifacts/computer_use_inloop/florence_eval_third20",
                     ROOT / "results/computer_use/m25_eval.json"),
    "tk_canvas": (ROOT / "artifacts/computer_use_inloop/tk_canvas/demo.json",
                  ROOT / "results/computer_use/tk_canvas_splits.json", None,
                  ROOT / "artifacts/computer_use_inloop/florence_tk_canvas",
                  ROOT / "results/computer_use/m28_canvas.json"),
    "eval_canvas": (ROOT / "artifacts/computer_use_inloop/eval_canvas/demo.json",
                    ROOT / "results/computer_use/eval_canvas_splits.json", None,
                    ROOT / "artifacts/computer_use_inloop/florence_eval_canvas",
                    ROOT / "results/computer_use/m28_eval.json"),
    "tk_radio": (ROOT / "artifacts/computer_use_inloop/tk_radio/demo.json",
                 ROOT / "results/computer_use/tk_radio_splits.json", None,
                 ROOT / "artifacts/computer_use_inloop/florence_tk_radio",
                 ROOT / "results/computer_use/m22_radio.json"),
    "eval_radio": (ROOT / "artifacts/computer_use_inloop/eval_radio/demo.json",
                   ROOT / "results/computer_use/eval_radio_splits.json", None,
                   ROOT / "artifacts/computer_use_inloop/florence_eval_radio",
                   ROOT / "results/computer_use/m22_eval.json"),
    "tk_check": (ROOT / "artifacts/computer_use_inloop/tk_check/demo.json",
                 ROOT / "results/computer_use/tk_check_splits.json", None,
                 ROOT / "artifacts/computer_use_inloop/florence_tk_check",
                 ROOT / "results/computer_use/m20_check.json"),
    "eval_check": (ROOT / "artifacts/computer_use_inloop/eval_check/demo.json",
                   ROOT / "results/computer_use/eval_check_splits.json", None,
                   ROOT / "artifacts/computer_use_inloop/florence_eval_check",
                   ROOT / "results/computer_use/m20_eval.json"),
    "tk_g26": (ROOT / "artifacts/computer_use_inloop/tk_g26/demo.json",
               ROOT / "results/computer_use/tk_g26_splits.json", None,
               ROOT / "artifacts/computer_use_inloop/florence_tk_g26",
               ROOT / "results/computer_use/m19_g26.json"),
    "tk_g34": (ROOT / "artifacts/computer_use_inloop/tk_g34/demo.json",
               ROOT / "results/computer_use/tk_g34_splits.json", None,
               ROOT / "artifacts/computer_use_inloop/florence_tk_g34",
               ROOT / "results/computer_use/m19_g34.json"),
    "eval_g34": (ROOT / "artifacts/computer_use_inloop/eval_g34/demo.json",
                 ROOT / "results/computer_use/eval_g34_splits.json", None,
                 ROOT / "artifacts/computer_use_inloop/florence_eval_g34",
                 ROOT / "results/computer_use/m19_eval.json"),
    "tk_column": (ROOT / "artifacts/computer_use_inloop/tk_column/demo.json",
                  ROOT / "results/computer_use/tk_column_splits.json", None,
                  ROOT / "artifacts/computer_use_inloop/florence_tk_column",
                  ROOT / "results/computer_use/m18_column.json"),
    "eval_col": (ROOT / "artifacts/computer_use_inloop/eval_col/demo.json",
                 ROOT / "results/computer_use/eval_col_splits.json", None,
                 ROOT / "artifacts/computer_use_inloop/florence_eval_col",
                 ROOT / "results/computer_use/m18_eval.json"),
    "tk_wide_nominal": (ROOT / "artifacts/computer_use_inloop/tk_wide/demo_nominal.json",
                        ROOT / "results/computer_use/m3k_splits.json",
                        None,
                        ROOT / "artifacts/computer_use_inloop/florence_tk_wide_nominal",
                        ROOT / "results/computer_use/m3s_b1_florence.json"),
    "diag_live14": (ROOT / "artifacts/computer_use_inloop/diag_live14/demo.json",
                    ROOT / "results/computer_use/diag_live14_splits.json", None,
                    ROOT / "artifacts/computer_use_inloop/florence_diag_live14",
                    ROOT / "results/computer_use/diag_live14_eval.json"),
    "eval_distinct_j60": (ROOT / "artifacts/computer_use_inloop/eval_distinct/demo_j60.json",
                         ROOT / "results/computer_use/eval_distinct_splits.json", None,
                         ROOT / "artifacts/computer_use_inloop/florence_eval_distinct_j60",
                         ROOT / "results/computer_use/eval_distinct_j60_eval.json"),
    "eval_distinct": (ROOT / "artifacts/computer_use_inloop/eval_distinct/demo.json",
                     ROOT / "results/computer_use/eval_distinct_splits.json", None,
                     ROOT / "artifacts/computer_use_inloop/florence_eval_distinct",
                     ROOT / "results/computer_use/eval_distinct_eval.json"),
    "eval30": (ROOT / "artifacts/computer_use_inloop/eval30/demo.json",
               ROOT / "results/computer_use/eval30_splits.json", None,
               ROOT / "artifacts/computer_use_inloop/florence_eval30",
               ROOT / "results/computer_use/eval30_eval.json"),
    "eval30d": (ROOT / "artifacts/computer_use_inloop/eval30d/demo.json",
                ROOT / "results/computer_use/eval30d_splits.json", None,
                ROOT / "artifacts/computer_use_inloop/florence_eval30d",
                ROOT / "results/computer_use/eval30d_eval.json"),
    "tk_wide_f20": (ROOT / "artifacts/computer_use_inloop/tk_wide_f20/demo.json",
                    ROOT / "results/computer_use/tk_wide_f20_splits.json", None,
                    ROOT / "artifacts/computer_use_inloop/florence_tk_wide_f20",
                    ROOT / "results/computer_use/m3s_v_f20.json"),
    "eval30f20": (ROOT / "artifacts/computer_use_inloop/eval30f20/demo.json",
                  ROOT / "results/computer_use/eval30f20_splits.json", None,
                  ROOT / "artifacts/computer_use_inloop/florence_eval30f20",
                  ROOT / "results/computer_use/eval30f20_eval.json"),
    "tk_sparse12": (ROOT / "artifacts/computer_use_inloop/tk_sparse12/demo.json",
                    ROOT / "results/computer_use/tk_sparse12_splits.json", None,
                    ROOT / "artifacts/computer_use_inloop/florence_tk_sparse12",
                    ROOT / "results/computer_use/m3w_sparse12.json"),
    "eval30s12": (ROOT / "artifacts/computer_use_inloop/eval30s12/demo.json",
                  ROOT / "results/computer_use/eval30s12_splits.json", None,
                  ROOT / "artifacts/computer_use_inloop/florence_eval30s12",
                  ROOT / "results/computer_use/eval30s12_eval.json"),
    "diag_live": (ROOT / "artifacts/computer_use_inloop/diag_live/demo.json",
                  ROOT / "results/computer_use/diag_live_splits.json", None,
                  ROOT / "artifacts/computer_use_inloop/florence_diag_live",
                  ROOT / "results/computer_use/diag_live_eval.json"),
    "qgis": (ROOT / "results/computer_use/m1d_train.json",
             ROOT / "results/computer_use/m1d_val.json",
             None,
             ROOT / "artifacts/computer_use_inloop/florence_qgis",
             ROOT / "results/computer_use/m2v_florence.json"),
}


def set_dataset(name):
    global DATA, SPLITS, WORK, CKPT, RESULT
    tr, va, _, work, res = DATASETS[name]
    DATA, WORK, RESULT = tr, work, res
    SPLITS = va
    CKPT = WORK / "student.pth"


# ---------------------------------------------------------------- data
def phrase_of(instruction: str) -> str:
    m = re.search(r"'([^']+)'", instruction or "")
    return m.group(1) if m else (instruction or "").strip()


def first_box(txt):
    """Florence sometimes repeats the same 4 loc tokens; take the first four."""
    locs = [int(v) for v in re.findall(r"<loc_(\d+)>", txt or "")]
    return locs[:4] if len(locs) >= 4 else None


def load_pairs():
    rows = json.load(open(DATA, encoding="utf-8"))
    if SPLITS:
        split_doc = json.load(open(SPLITS, encoding="utf-8"))
        if isinstance(split_doc, dict) and isinstance(split_doc.get("train"), list) \
                and isinstance(split_doc.get("val"), list) \
                and all(isinstance(v, str) for v in split_doc["train"] + split_doc["val"]):
            train_layouts, val_layouts = set(split_doc["train"]), set(split_doc["val"])
            train = [r for r in rows if r["meta"]["task"] in train_layouts]
            val = [r for r in rows if r["meta"]["task"] in val_layouts]
            return train, val
        # 数据集已拆好：DATA = 训练 json，SPLITS = 留出 json
        return rows, split_doc
    return rows, []


def loc_tokens(box, W, H):
    x, y, w, h = box
    vals = [x / W, y / H, (x + w) / W, (y + h) / H]
    return "".join(f"<loc_{max(0, min(BIN - 1, int(round(v * BIN))))}>" for v in vals)


# ---------------------------------------------------------------- model
def load_model(dtype="float32", res=0):
    import torch
    from transformers import AutoModelForCausalLM, AutoProcessor
    model = AutoModelForCausalLM.from_pretrained(MODEL, trust_remote_code=True,
                                                 torch_dtype=getattr(torch, dtype))
    proc = AutoProcessor.from_pretrained(MODEL, trust_remote_code=True)
    if res:
        proc.image_processor.size = {"height": int(res), "width": int(res)}
        print(f"[res] processor input {res}x{res}", flush=True)
    return model, proc


def box_of(row):
    """rect from meta when present, else a fixed 120x24 box centred on the click point."""
    rect = row["meta"].get("rect")
    if rect:
        return rect
    p = row["params"]
    return [p["x"] - 60, p["y"] - 12, 120, 24]


def jitter_box(row, box):
    """Deterministic per-row jitter of the crop origin, clamped to the screen."""
    if not CROP_JITTER:
        return box
    import zlib
    seed = zlib.crc32(str(row["id"]).encode())
    dx = (seed % (2 * CROP_JITTER + 1)) - CROP_JITTER
    dy = ((seed // 7919) % (2 * CROP_JITTER + 1)) - CROP_JITTER
    x, y, w, h = box
    sw, sh = row["screen"]
    return (max(0, min(x + dx, sw - w)), max(0, min(y + dy, sh - h)), w, h)


def crop_box_for(row):
    """The crop this row is trained/evaluated with (None = full screenshot)."""
    if CROP is not None:
        return CROP
    if TASK_CROP:
        return TASK_CROP.get(row["meta"]["task"])
    if SHOT_CROP:
        return SHOT_CROP.get(row["screenshot"])
    return None


def crop_image(row):
    from PIL import Image
    img = Image.open(row["screenshot"]).convert("RGB")
    box = crop_box_for(row)
    if box is None:
        return img, 0, 0
    if CROP_JITTER:
        box = jitter_box(row, box)
    x, y, w, h = box
    kx = img.size[0] / row["screen"][0]
    ky = img.size[1] / row["screen"][1]
    box = (int(x * kx), int(y * ky), int((x + w) * kx), int((y + h) * ky))
    return img.crop(box), x, y


def build_example(proc, row):
    from PIL import Image
    img, off_x, off_y = crop_image(row)
    # rect/params are in SCREEN coordinates; screenshots may be downscaled (QGIS: 1536x864 vs 2560x1440),
    # so labels must be normalised by the screen size, not by the image size.
    sw, sh = row["screen"]
    inputs = proc(text=TASK + phrase_of(row["instruction"]) + " button", images=img,
                  return_tensors="pt")
    bx, by, bw, bh = box_of(row)
    active = crop_box_for(row)
    if active is not None:
        bx, by = bx - off_x, by - off_y
        sw, sh = active[2], active[3]
    label = loc_tokens([bx, by, bw, bh], sw, sh)
    labels = proc.tokenizer(label, return_tensors="pt", add_special_tokens=False).input_ids
    return inputs, labels


# ---------------------------------------------------------------- modes
def mode_build():
    from PIL import Image
    train, val = load_pairs()
    WORK.mkdir(parents=True, exist_ok=True)
    for tag, rows in (("train", train), ("val", val)):
        for r in rows:
            assert Path(r["screenshot"]).exists(), r["screenshot"]
        imgs = {r["screenshot"] for r in rows}
        print(f"[{tag}] pairs={len(rows)} layouts={len(imgs)}")
    sample = train[0]
    img = Image.open(sample["screenshot"])
    print("[sample]", sample["id"], phrase_of(sample["instruction"]),
          loc_tokens(sample["meta"]["rect"], *img.size))
    return 0


def mode_labels(args):
    """Report label health: how many distinct targets, how many clamped, any degenerate cluster.

    This is the check that would have caught the old instrument: with a global crop, 12% of the
    1080 training rows collapsed to the single label (999,999,999,999) (M3S_CROP_AUDIT.md).
    """
    train, val = load_pairs()
    from collections import Counter
    for tag, rows in (("train", train), ("val", val)):
        per = Counter()
        clamp = 0
        errs = []
        for r in rows:
            active = crop_box_for(r)
            bx, by, bw, bh = box_of(r)
            if active is not None:
                if CROP_JITTER:
                    active = jitter_box(r, active)
                bx, by = bx - active[0], by - active[1]
                sw, sh = active[2], active[3]
            else:
                sw, sh = r["screen"]
            lab = loc_tokens([bx, by, bw, bh], sw, sh)
            per[lab] += 1
            toks = [int(v) for v in re.findall(r"<loc_(\d+)>", lab)]
            if any(v in (0, 999) for v in toks):
                clamp += 1
            # how far is the label from the truth, in screen pixels? clamping shows up here
            ox, oy = (active[0], active[1]) if active is not None else (0, 0)
            lx = ox + (toks[0] + toks[2]) / 2 / 1000.0 * sw
            ly = oy + (toks[1] + toks[3]) / 2 / 1000.0 * sh
            tx, ty = bx + ox + bw / 2.0, by + oy + bh / 2.0
            errs.append(((lx - tx) ** 2 + (ly - ty) ** 2) ** 0.5)
        n = len(rows)
        top, topn = per.most_common(1)[0] if per else ("-", 0)
        errs.sort()
        med = errs[len(errs) // 2] if errs else 0.0
        p90 = errs[int(len(errs) * 0.9)] if errs else 0.0
        print(f"[labels:{tag}] rows={n} distinct={len(per)} "
              f"top={topn} ({100.0 * topn / max(n, 1):.0f}%) clamped={clamp} "
              f"({100.0 * clamp / max(n, 1):.0f}%)")
        print(f"[labels:{tag}] label error px: median={med:.0f} p90={p90:.0f} max={errs[-1]:.0f}"
              if errs else "")
        print(f"[labels:{tag}] top label: {top}")
    return 0


def mode_train(args):
    import torch
    from torch.optim import AdamW

    train, val = load_pairs()
    model, proc = load_model(args.dtype, int(getattr(args, "res", 0)))
    if args.freeze_vision:
        frozen = 0
        for name, prm in model.named_parameters():
            if "vision" in name.lower():
                prm.requires_grad = False
                frozen += prm.numel()
        print(f"[train] vision frozen: {frozen/1e6:.0f}M params", flush=True)
    model.train()
    model.to("cuda")
    params = [p for p in model.parameters() if p.requires_grad]
    if args.optim == "adamw8bit":
        import bitsandbytes as bnb
        opt = bnb.optim.AdamW8bit(params, lr=args.lr)
        print("[train] optimizer = AdamW8bit", flush=True)
    else:
        opt = AdamW(params, lr=args.lr)
        print(f"[train] optimizer = AdamW (fp32 states ~{sum(p.numel() for p in params)*8/2**30:.1f} GB)",
              flush=True)
    scaler = torch.amp.GradScaler("cuda")
    print(f"[train] pairs={len(train)} val={len(val)} epochs={args.epochs}", flush=True)

    best = (1e9, -1)
    step = 0
    for ep in range(1, args.epochs + 1):
        t0, tot, n = time.time(), 0.0, 0
        order = list(range(len(train)))
        for i in order:
            inputs, labels = build_example(proc, train[i])
            inputs = {k: v.to("cuda") for k, v in inputs.items()}
            labels = labels.to("cuda")
            with torch.autocast("cuda", dtype=torch.float16):
                out = model(input_ids=inputs["input_ids"],
                            pixel_values=inputs["pixel_values"], labels=labels)
                loss = out.loss / args.accum
            scaler.scale(loss).backward()
            tot += float(loss) * args.accum
            n += 1
            if (i + 1) % args.accum == 0:
                scaler.step(opt)
                scaler.update()
                opt.zero_grad(set_to_none=True)
                step += 1
        print(f"[ep {ep}] loss={tot / max(n, 1):.4f} steps={step} {time.time() - t0:.0f}s", flush=True)
        if ep % args.eval_every == 0 or ep == args.epochs:
            hit, med = evaluate(model, proc, val, limit=args.eval_limit)
            print(f"[ep {ep}] held-out hit={hit:.3f} median={med:.0f}px", flush=True)
            if (1 - hit) < best[0]:
                best = (1 - hit, ep)
                WORK.mkdir(parents=True, exist_ok=True)
                torch.save(model.state_dict(), CKPT)
                print(f"[ep {ep}] saved {CKPT.name}", flush=True)
    WORK.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), WORK / "final.pth")
    print(f"[save] final.pth", flush=True)
    hit_tr, med_tr = evaluate(model, proc, train, limit=args.train_eval_limit, verbose=True)
    print(f"[train-fit] n<= {args.train_eval_limit or len(train)} hit={hit_tr:.3f} median={med_tr:.0f}px",
          flush=True)
    print(f"[done] best held-out hit={1 - best[0]:.3f} @ep{best[1]}")
    return 0


def evaluate(model, proc, val, limit=0, verbose=False, gen_tokens=32, beams=3):
    global CROP_JITTER
    saved_jitter = CROP_JITTER
    CROP_JITTER = 0            # 评测不抖动
    import numpy as np
    import torch
    from PIL import Image
    model.eval()
    errs = []
    per_shot = {}
    per_row = []
    rows = val[:limit] if limit else val
    for r in rows:
        img, off_x, off_y = crop_image(r)
        W, H = img.size
        prompt = TASK + phrase_of(r["instruction"]) + " button"
        inputs = proc(text=prompt, images=img, return_tensors="pt").to("cuda")
        with torch.no_grad():
            gen = model.generate(input_ids=inputs["input_ids"],
                                 pixel_values=inputs["pixel_values"],
                                 max_new_tokens=gen_tokens, num_beams=beams, do_sample=False)
        txt = proc.batch_decode(gen, skip_special_tokens=False)[0]
        if verbose and len(errs) < 3:
            print(f"    raw[{r['id']}]: {txt[:90]!r}", flush=True)
        b = first_box(txt)       # 取前 4 个 loc token（重复生成会被 post_process 误判为多边形）
        if b is None:
            errs.append(9.9)
            per_shot.setdefault(str(r.get("screenshot", "?")), []).append(9.9)
            per_row.append([r.get("id"), None, None, r["params"]["x"], r["params"]["y"]])
            continue
        sw, sh = r["screen"]
        active = crop_box_for(r)
        if active is not None:
            cx = off_x + (b[0] + b[2]) / 2 / BIN * active[2]
            cy = off_y + (b[1] + b[3]) / 2 / BIN * active[3]
        else:
            cx = (b[0] + b[2]) / 2 / BIN * sw
            cy = (b[1] + b[3]) / 2 / BIN * sh
        tx, ty = r["params"]["x"], r["params"]["y"]
        _e = float(np.hypot(cx / sw - tx / sw, cy / sh - ty / sh))
        errs.append(_e)
        per_shot.setdefault(str(r.get("screenshot", "?")), []).append(_e)
        per_row.append([r.get("id"), round(cx, 1), round(cy, 1), tx, ty])
    e = np.array(errs)
    CROP_JITTER = saved_jitter
    model.train()
    evaluate.last_per_shot = per_shot
    evaluate.last_rows = per_row
    return float((e <= 0.01).mean()), float(np.median(e) * 2560)


def mode_eval(args):
    import numpy as np
    import torch

    _, val = load_pairs()
    model, proc = load_model(args.dtype, int(getattr(args, "res", 0)))
    ckpt = Path(args.eval_ckpt) if getattr(args, "eval_ckpt", "") else CKPT
    if ckpt.exists():
        model.load_state_dict(torch.load(ckpt, map_location="cpu"), strict=False)
        print(f"[eval] loaded {ckpt.name}")
    model.to("cuda")
    hit, med = evaluate(model, proc, val, verbose=bool(getattr(args, "verbose", 0)),
                        gen_tokens=int(getattr(args, "gen_tokens", 32)),
                        beams=int(getattr(args, "beams", 3)))
    print(f"[eval] held-out n={len(val)} hit@26px={hit:.3f} median={med:.0f}px")
    _ps = getattr(evaluate, "last_per_shot", {})
    if _ps:
        _per = {k: (sum(1 for e in v if e <= 0.01) / len(v), len(v)) for k, v in _ps.items()}
        _hits = sorted(h for h, _ in _per.values())
        print(f"[eval] per-shot layouts={len(_per)} best={max(_hits):.2f} worst={min(_hits):.2f} "
              f"median={_hits[len(_hits)//2]:.2f}", flush=True)
    print("[ref] zero-shot 0/12 | 220M trained 0/12 | UGround-2B 12/12 | Qwen3-VL-8B 11/12")
    out = Path(args.out) if args.out else RESULT
    out.write_text(json.dumps({"arm": MODEL, "n": len(val),
                               "hit_rate": hit, "median_px": med,
                               "per_shot": {k: [round(sum(1 for e in v if e <= 0.01) / len(v), 3), len(v)]
                                            for k, v in getattr(evaluate, "last_per_shot", {}).items()},
                               "rows": getattr(evaluate, "last_rows", []),
                               "ckpt": str(ckpt) if ckpt.exists() else None},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {out}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="build",
                    choices=["build", "train", "eval", "dry", "all", "labels"])
    ap.add_argument("--eval-ckpt", default="",
                    help="mode=eval 时指定权重（默认 work/student.pth；用 --crop-follow 时该文件是"
                         "按旧的坏 held-out 指标挑的，应改用 final.pth）")
    ap.add_argument("--dataset", default="tk", choices=sorted(DATASETS))
    ap.add_argument("--model", default="", help="覆盖默认 Florence 权重（ladder 实验用）")
    ap.add_argument("--work", default="", help="覆盖工作目录（避免覆盖已有的学生权重）")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--accum", type=int, default=2)
    ap.add_argument("--crop-shift", default="",
                    help="diagnostic: shift every per-shot crop origin by \"dx,dy\" px")
    ap.add_argument("--gen-tokens", type=int, default=32)
    ap.add_argument("--beams", type=int, default=3)
    ap.add_argument("--verbose", type=int, default=0)
    ap.add_argument("--dtype", default="float32")
    ap.add_argument("--optim", default="adamw", choices=["adamw", "adamw8bit"],
                    help="0.77B 全量微调在 fp32 AdamW 下需 14.3GB，必须用 8-bit 状态")
    ap.add_argument("--freeze-vision", action="store_true",
                    help="只训语言侧（显存不够时的预注册降级项）")
    ap.add_argument("--eval-every", type=int, default=4)
    ap.add_argument("--eval-limit", type=int, default=0)
    ap.add_argument("--train-eval-limit", type=int, default=24)
    ap.add_argument("--out", default="", help="覆盖结果 json 路径")
    ap.add_argument("--crop", default="", help="窗口裁剪 x,y,w,h（屏幕坐标）")
    ap.add_argument("--crop-per-task", action="store_true",
                    help="每个录制裁剪到其自身目标并集 + 20px（上界实验，用到目标位置）")
    ap.add_argument("--crop-follow", action="store_true",
                    help="每张截图按自身窗口居中裁剪（尺寸取 --crop 的 w,h），"
                         "多窗口位置数据集必须用这个：单一固定框对每次采集都错位")
    ap.add_argument("--crop-margin", type=int, default=20)
    ap.add_argument("--deterministic", type=int, default=0,
                    help="1 = ask torch for deterministic kernels (needed to tell seed variance from luck)")
    ap.add_argument("--res", type=int, default=0,
                    help="processor input square size; 0 = model default 768. Training and eval must match")
    ap.add_argument("--crop-dy", type=int, default=0,
                    help="shift every per-shot crop origin down by N px so the grid sits higher (smaller ny)")
    ap.add_argument("--seed", type=int, default=-1,
                    help="固定 torch/numpy/random 种子；-1 = 不固定")
    ap.add_argument("--crop-jitter", type=int, default=0,
                    help="训练时裁剪原点随机抖动幅度（px，0=关闭）")
    args = ap.parse_args()
    if int(getattr(args, "deterministic", 0)):
        import torch as _t
        _t.use_deterministic_algorithms(True, warn_only=True)
        _t.backends.cudnn.deterministic = True
        _t.backends.cudnn.benchmark = False
        try:                       # SDPA attention kernels use atomics; force the math backend
            _t.backends.cuda.enable_flash_sdp(False)
            _t.backends.cuda.enable_mem_efficient_sdp(False)
            _t.backends.cuda.enable_math_sdp(True)
            print("[det] SDPA forced to math backend", flush=True)
        except Exception as e:     # noqa: BLE001
            print(f"[det] could not restrict SDPA: {e}", flush=True)
        print("[det] deterministic kernels requested", flush=True)
    if args.seed >= 0:
        import random
        import numpy as _np
        import torch as _torch
        random.seed(args.seed)
        _np.random.seed(args.seed)
        _torch.manual_seed(args.seed)
        if _torch.cuda.is_available():
            _torch.cuda.manual_seed_all(args.seed)
        print(f"[cfg] seed={args.seed}")
    global MODEL
    set_dataset(args.dataset)
    if args.model:
        MODEL = args.model
    if args.work:
        global WORK, CKPT
        WORK = Path(args.work)
        CKPT = WORK / "student.pth"
    if args.crop:
        global CROP
        CROP = tuple(int(v) for v in args.crop.split(","))
    if args.crop_jitter:
        global CROP_JITTER
        CROP_JITTER = args.crop_jitter
        print(f"[cfg] crop jitter +/-{CROP_JITTER}px (training only)")
    if args.crop_per_task:
        global TASK_CROP
        all_rows = list(load_pairs()[0]) + list(load_pairs()[1])
        agg = {}
        for r in all_rows:
            x, y, w, h = box_of(r)
            t = r["meta"]["task"]
            if t not in agg:
                agg[t] = [x, y, x + w, y + h]
            else:
                a = agg[t]
                a[0] = min(a[0], x); a[1] = min(a[1], y)
                a[2] = max(a[2], x + w); a[3] = max(a[3], y + h)
        m = args.crop_margin
        TASK_CROP = {t: (a[0] - m, a[1] - m, (a[2] - a[0]) + 2 * m, (a[3] - a[1]) + 2 * m)
                     for t, a in agg.items()}
        print(f"[cfg] per-task crop for {len(TASK_CROP)} recordings, e.g. "
              f"{list(TASK_CROP.items())[0]}")
    if args.crop_follow:
        global SHOT_CROP
        if not CROP:
            ap.error("--crop-follow 需要 --crop x,y,w,h 给出裁剪尺寸（x,y 会按每张截图重算）")
        cw, ch = CROP[2], CROP[3]
        tr_rows, va_rows = load_pairs()
        per = {}
        for r in list(tr_rows) + list(va_rows):
            x, y, w, h = box_of(r)
            a = per.setdefault(r["screenshot"], [x, y, x + w, y + h])
            a[0] = min(a[0], x); a[1] = min(a[1], y)
            a[2] = max(a[2], x + w); a[3] = max(a[3], y + h)
        for shot, a in per.items():
            cx, cy = (a[0] + a[2]) / 2.0, (a[1] + a[3]) / 2.0
            sw, sh = next(r["screen"] for r in list(tr_rows) + list(va_rows)
                          if r["screenshot"] == shot)
            x = int(round(cx - cw / 2.0))
            y = int(round(cy - ch / 2.0)) + int(getattr(args, "crop_dy", 0))
            SHOT_CROP[shot] = (max(0, min(x, sw - cw)), max(0, min(y, sh - ch)), cw, ch)
        CROP = None          # 走 crop_box_for 的 SHOT_CROP 分支
        if getattr(args, "crop_shift", ""):
            sdx, sdy = (int(v) for v in str(args.crop_shift).split(","))
            SHOT_CROP.update({k: (v[0] + sdx, v[1] + sdy, v[2], v[3])
                             for k, v in SHOT_CROP.items()})
            print(f"[cfg] crop origins shifted by {sdx},{sdy} px (diagnostic)", flush=True)
        sizes = {(v[2], v[3]) for v in SHOT_CROP.values()}
        origins = [(v[0], v[1]) for v in SHOT_CROP.values()]
        print(f"[cfg] per-shot crop: {len(SHOT_CROP)} screenshots, size {sizes}, "
              f"origins x {min(o[0] for o in origins)}-{max(o[0] for o in origins)} "
              f"y {min(o[1] for o in origins)}-{max(o[1] for o in origins)}")
    if SHOT_CROP:
        _b = next(iter(SHOT_CROP.values()))
        shown = f"per-shot({len(SHOT_CROP)} shots, {_b[2]}x{_b[3]})"
    else:
        shown = CROP
    print(f"[cfg] model={MODEL} work={WORK} crop={shown}")
    if args.mode == "labels":
        return mode_labels(args)
    if args.mode == "dry":
        import torch as _torch
        train, _ = load_pairs()
        model, proc = load_model(args.dtype, int(getattr(args, "res", 0)))
        model.to("cuda").eval()
        for row in train[:2]:
            inputs, labels = build_example(proc, row)
            with _torch.no_grad():
                out = model(input_ids=inputs["input_ids"].to("cuda"),
                            pixel_values=inputs["pixel_values"].to("cuda"),
                            labels=labels.to("cuda"))
            print(f"[dry] {row['id']} loss={float(out.loss):.3f}")
        print("[dry] ok")
        return 0
    if args.mode in ("build", "all"):
        rc = mode_build()
        if rc or args.mode == "build":
            return rc
    if args.mode in ("train", "all"):
        rc = mode_train(args)
        if rc:
            return rc
    return mode_eval(args)


if __name__ == "__main__":
    raise SystemExit(main())
