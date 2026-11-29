"""U1：在同一把尺子（unique_bench）上评测 UGround-2B。

只跑 held-out（266 条），避免与 F1 臂的 in-sample 混淆。
判据与 score_unique_bench.py 一致：输出图像像素，交给它算容差曲线。

用法：
    TRANSFORMERS_OFFLINE=1 python experiments/computer_use/eval_uground_unique.py --split held-out
"""
import argparse
import json
import sys
import time
from pathlib import Path

import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

from audit_eval import UGROUND_PROMPT, _parse_xy  # noqa: E402

BENCH = ROOT / "artifacts/computer_use_inloop/unique_bench.json"
OUT = ROOT / "results/computer_use/uground_unique.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="osunlp/UGround-V1-2B")
    ap.add_argument("--split", default="held-out", choices=["held-out", "seen", "all"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()

    bench = json.loads(BENCH.read_text(encoding="utf-8"))["rows"]
    rows = [r for r in bench if args.split == "all" or r["split"] == args.split]
    if args.limit:
        rows = rows[:args.limit]
    print(f"[bench] {len(rows)} 条（split={args.split}）", flush=True)

    out_path = Path(args.out)
    done = {}
    if out_path.exists():
        for r in json.loads(out_path.read_text(encoding="utf-8")).get("rows", []):
            done[r["id"]] = r
        print(f"[resume] 已有 {len(done)} 条", flush=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    from transformers import AutoProcessor, Qwen2VLForConditionalGeneration

    proc = AutoProcessor.from_pretrained(args.model)
    model = Qwen2VLForConditionalGeneration.from_pretrained(
        args.model, torch_dtype=torch.bfloat16, device_map=device).eval()
    print(f"[uground] loaded on {device}", flush=True)

    t0 = time.time()
    results = []
    for i, r in enumerate(rows):
        if r["id"] in done:
            results.append(done[r["id"]])
            continue
        img = Image.open(r["image"]).convert("RGB")
        msgs = [{"role": "user", "content": [
            {"type": "image"},
            {"type": "text", "text": UGROUND_PROMPT.format(desc=r["instruction"])}]}]
        text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[img], return_tensors="pt").to(device)
        ts = time.time()
        with torch.no_grad():
            gen = model.generate(**inputs, max_new_tokens=32, do_sample=False)
        lat = time.time() - ts
        ans = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:],
                                skip_special_tokens=True)[0]
        pt = _parse_xy(ans)
        W, H = r["image_size"]
        rec = {"id": r["id"], "split": r["split"],
               "px": round(pt[0] * W, 1) if pt else None,
               "py": round(pt[1] * H, 1) if pt else None,
               "raw": ans.strip()[:80], "latency_s": round(lat, 2)}
        results.append(rec)
        if (i + 1) % 10 == 0:
            el = time.time() - t0
            rate = el / max(i + 1, 1)
            print(f"  [{i+1}/{len(rows)}] {rate:.1f}s/条  剩余≈{(len(rows)-i-1)*rate/60:.0f}min",
                  flush=True)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps({"model": args.model, "split": args.split,
                                            "rows": results}, ensure_ascii=False),
                                encoding="utf-8")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({"model": args.model, "split": args.split,
                                    "n": len(results), "rows": results},
                                   ensure_ascii=False), encoding="utf-8")
    ok = sum(1 for r in results if r["px"] is not None)
    print(f"[out] {out_path}  n={len(results)} parsed={ok} "
          f"总耗时={(time.time()-t0)/60:.1f}min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
