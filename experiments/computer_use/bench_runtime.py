"""M109 offline runtime benchmark on saved eval_distinct2 frames.

Compares eager model.generate against torch.compile of the submodules actually used by
Florence-2 generate (`vision_tower.forward_features_unpool` + `language_model.forward`),
for the online setting: fp16, 1072x508 crop, beams=3, max_new_tokens=8.
Writes results/computer_use/m109_runtime_bench.json.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModelForCausalLM, AutoProcessor  # noqa: E402
import finetune_florence_tk as F  # noqa: E402


def load_frames(n_frames, cw, ch):
    rows = json.load(open(ROOT / "artifacts/computer_use_inloop/eval_distinct2/demo.json", encoding="utf-8"))
    try:
        sp = json.load(open(ROOT / "results/computer_use/eval_distinct2_splits.json", encoding="utf-8"))
        val_layouts = set(sp.get("val", [])) if isinstance(sp, dict) else set()
        val = [r for r in rows if r.get("meta", {}).get("task") in val_layouts] if val_layouts else rows
    except Exception:
        val = rows
    if not val:
        val = rows
    by_shot = {}
    for r in val:
        by_shot.setdefault(r["screenshot"], []).append(r)
    frames = []
    for shot, rs in list(by_shot.items())[:n_frames]:
        x0 = y0 = 10**9
        x1 = y1 = -10**9
        for r in rs:
            bx, by, bw, bh = F.box_of(r)
            x0, y0 = min(x0, bx), min(y0, by)
            x1, y1 = max(x1, bx + bw), max(y1, by + bh)
        sw, sh = rs[0]["screen"]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        bx = max(0, min(int(round(cx - cw / 2.0)), sw - cw))
        by_ = max(0, min(int(round(cy - ch / 2.0)), sh - ch))
        img = Image.open(shot).convert("RGB")
        kx, ky = img.size[0] / sw, img.size[1] / sh
        feed = img.crop((int(bx * kx), int(by_ * ky), int((bx + cw) * kx), int((by_ + ch) * ky)))
        prompt = F.TASK + F.phrase_of(rs[0]["instruction"]) + " button"
        frames.append({"id": rs[0]["id"], "image": feed, "prompt": prompt,
                       "truth": [rs[0]["params"]["x"], rs[0]["params"]["y"]], "crop": [bx, by_, cw, ch]})
    return frames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=12)
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--beams", type=int, default=3)
    ap.add_argument("--ntok", type=int, default=8)
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/computer_use_inloop/florence_tk_distinct2/student.pth"))
    ap.add_argument("--out", default=str(ROOT / "results/computer_use/m109_runtime_bench.json"))
    ap.add_argument("--skip-compile", action="store_true", help="skip torch.compile and only run fallback toggles")
    args = ap.parse_args()

    frames = load_frames(args.frames, 1072, 508)
    print(f"[data] frames={len(frames)} unique screenshots", flush=True)
    model = AutoModelForCausalLM.from_pretrained(F.MODEL, trust_remote_code=True, torch_dtype=torch.float16)
    model.load_state_dict(torch.load(args.ckpt, map_location="cpu"), strict=False)
    model.to("cuda").eval()
    proc = AutoProcessor.from_pretrained(F.MODEL, trust_remote_code=True)

    proc_times = []
    prepped = []
    for fr in frames:
        t0 = time.perf_counter()
        inputs = proc(text=fr["prompt"], images=fr["image"], return_tensors="pt").to("cuda")
        inputs["pixel_values"] = inputs["pixel_values"].to(torch.float16)
        torch.cuda.synchronize()
        proc_times.append((time.perf_counter() - t0) * 1000.0)
        prepped.append(inputs)
    print(f"[proc] median={statistics.median(proc_times):.1f} ms", flush=True)

    def run_generate(inputs):
        with torch.no_grad():
            gen = model.generate(input_ids=inputs["input_ids"], pixel_values=inputs["pixel_values"],
                                 max_new_tokens=args.ntok, num_beams=args.beams, do_sample=False)
        txt = proc.batch_decode(gen, skip_special_tokens=False)[0]
        return txt

    def measure(label, n_repeats):
        for i in range(3):
            run_generate(prepped[i % len(prepped)])
        times, boxes = [], []
        for _ in range(n_repeats):
            for inputs in prepped:
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                txt = run_generate(inputs)
                torch.cuda.synchronize()
                dt = (time.perf_counter() - t0) * 1000.0
                times.append(dt)
                b = F.first_box(txt)
                boxes.append(None if b is None else ((b[0] + b[2]) / 2 / 1000, (b[1] + b[3]) / 2 / 1000))
        return {"arm": label, "times_ms": [round(t, 2) for t in times],
                "median_ms": round(statistics.median(times), 2),
                "mean_ms": round(statistics.mean(times), 2), "boxes": boxes}

    result = {"meta": {"frames": len(frames), "repeats": args.repeats, "beams": args.beams,
                       "ntok": args.ntok, "dtype": "fp16", "ckpt": args.ckpt,
                       "processor_median_ms": round(statistics.median(proc_times), 1)},
              "arms": [], "errors": []}

    base = measure("eager", args.repeats)
    result["arms"].append(base)
    print(f"[eager] median={base['median_ms']} ms mean={base['mean_ms']} ms", flush=True)

    # full pipeline sample for eager (processor + generate + decode) on one pass
    full_times = []
    for inputs in prepped:
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        run_generate(inputs)
        torch.cuda.synchronize()
        full_times.append((time.perf_counter() - t0) * 1000.0)
    # note: proc time is measured above separately; sum median(proc)+median(gen) approximates full step model path

    # torch.compile of the submodules generate actually calls (outer model.compile is bypassed: generate
    # calls self.language_model.generate and vision_tower.forward_features_unpool directly)
    compile_s = None
    if not args.skip_compile:
        orig_vision = model.vision_tower.forward_features_unpool
        orig_lm = model.language_model.forward
        try:
            t0 = time.perf_counter()
            model.vision_tower.forward_features_unpool = torch.compile(model.vision_tower.forward_features_unpool)
            model.language_model.forward = torch.compile(model.language_model.forward)
            _ = run_generate(prepped[0])
            torch.cuda.synchronize()
            compile_s = time.perf_counter() - t0
            print(f"[compile] first call+compile wall={compile_s:.1f}s", flush=True)
        except Exception as e:  # noqa: BLE001
            model.vision_tower.forward_features_unpool = orig_vision
            model.language_model.forward = orig_lm
            result["errors"].append(f"torch.compile submodules: {type(e).__name__}: {e}")
            print(f"[compile] failed: {type(e).__name__}: {e}", flush=True)

    if compile_s is not None:
        try:
            arm = measure("torch.compile(modules)", args.repeats)
            arm["compile_s"] = round(compile_s, 1)
            result["arms"].append(arm)
            print(f"[compile] median={arm['median_ms']} ms mean={arm['mean_ms']} ms", flush=True)
        except Exception as e:  # noqa: BLE001
            result["errors"].append(f"compiled measure: {type(e).__name__}: {e}")
            print(f"[compile] measure failed: {type(e).__name__}: {e}", flush=True)

    # fallback runtime toggles only if compile produced no working arm
    if len(result["arms"]) == 1:
        try:
            torch.backends.cudnn.benchmark = True
            arm = measure("cudnn.benchmark", args.repeats)
            result["arms"].append(arm)
            print(f"[cudnn.benchmark] median={arm['median_ms']} ms", flush=True)
        except Exception as e:  # noqa: BLE001
            result["errors"].append(f"cudnn.benchmark: {type(e).__name__}: {e}")

    base_boxes = base["boxes"]
    for arm in result["arms"]:
        diffs, same = [], 0
        for a, b in zip(base_boxes, arm["boxes"]):
            if a is None and b is None:
                same += 1
            elif a is not None and b is not None:
                d = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
                diffs.append(d)
                if d <= 2.0:
                    same += 1
        arm["output_consistent"] = int(same == len(base_boxes))
        arm["max_box_diff_frac"] = round(max(diffs), 4) if diffs else None
        arm["speedup_vs_eager"] = round(base["median_ms"] / arm["median_ms"], 3)

    if len(result["arms"]) > 1:
        best = max(result["arms"][1:], key=lambda a: a["speedup_vs_eager"])
        result["best_arm"] = best["arm"]
        result["best_speedup"] = best["speedup_vs_eager"]
        result["model_saving_ms"] = round(base["median_ms"] - best["median_ms"], 1)
        result["projected_step_ms_from_189"] = round(189.0 - max(0.0, result["model_saving_ms"]), 1)
        result["pass_ge_10pct"] = bool(best["output_consistent"] and best["speedup_vs_eager"] >= 1.10)
    else:
        result["best_arm"] = None
        result["best_speedup"] = 1.0
        result["model_saving_ms"] = 0.0
        result["projected_step_ms_from_189"] = 189.0
        result["pass_ge_10pct"] = False

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[out] {args.out}", flush=True)
    print(f"[summary] eager={base['median_ms']}ms proc={result['meta']['processor_median_ms']}ms "
          f"best={result['best_arm']} speedup={result['best_speedup']} "
          f"saving={result['model_saving_ms']}ms projected_step={result['projected_step_ms_from_189']}ms "
          f"pass_ge_10pct={result['pass_ge_10pct']}", flush=True)


if __name__ == "__main__":
    main()
