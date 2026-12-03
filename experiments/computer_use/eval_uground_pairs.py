"""M3-a 用：UGround 在"同一批配对样本"上的 follow 率（与 M1-b 头对头）。

输入 demo-like json（screenshot / instruction / params / screen），输出像素坐标。
用法：
    python experiments/computer_use/eval_uground_pairs.py --data <json> --out <json>
"""
import argparse
import json
import sys
import time
from pathlib import Path

import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "experiments" / "computer_use")]
from audit_eval import UGROUND_PROMPT, _parse_xy  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="osunlp/UGround-V1-2B")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rows = json.load(open(args.data, encoding="utf-8"))
    if args.limit:
        rows = rows[:args.limit]
    out_path = Path(args.out)
    done = {}
    if out_path.exists():
        for r in json.loads(out_path.read_text(encoding="utf-8")).get("rows", []):
            done[r["id"]] = r
        print(f"[resume] {len(done)}", flush=True)

    from transformers import AutoProcessor, Qwen2VLForConditionalGeneration

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    proc = AutoProcessor.from_pretrained(args.model)
    model = Qwen2VLForConditionalGeneration.from_pretrained(
        args.model, torch_dtype=torch.bfloat16, device_map=dev).eval()

    res = []
    t0 = time.time()
    for i, r in enumerate(rows):
        if r["id"] in done:
            res.append(done[r["id"]])
            continue
        img = Image.open(r["screenshot"]).convert("RGB")
        msgs = [{"role": "user", "content": [{"type": "image"},
                                             {"type": "text",
                                              "text": UGROUND_PROMPT.format(desc=r["instruction"])}]}]
        text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = proc(text=[text], images=[img], return_tensors="pt").to(dev)
        with torch.no_grad():
            gen = model.generate(**inputs, max_new_tokens=32, do_sample=False)
        ans = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:],
                                skip_special_tokens=True)[0]
        pt = _parse_xy(ans)
        W, H = r["screen"]
        res.append({"id": r["id"], "px": round(pt[0] * W, 1) if pt else None,
                    "py": round(pt[1] * H, 1) if pt else None, "raw": ans.strip()[:60]})
        if (i + 1) % 10 == 0:
            el = (time.time() - t0) / (i + 1)
            print(f"  [{i+1}/{len(rows)}] {el:.1f}s/条 剩余≈{(len(rows)-i-1)*el/60:.0f}min",
                  flush=True)
            out_path.write_text(json.dumps({"rows": res}, ensure_ascii=False), encoding="utf-8")

    out_path.write_text(json.dumps({"rows": res}, ensure_ascii=False), encoding="utf-8")
    print(f"[out] {out_path} n={len(res)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
