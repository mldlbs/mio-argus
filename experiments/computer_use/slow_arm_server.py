"""Slow-arm server: Qwen3-VL-8B (4-bit) behind a stdin/stdout JSON protocol.

Why a separate process: Florence needs transformers 4.51 (artifacts/audit_env) while Qwen3-VL needs the
main environment's transformers. A subprocess server lets one evaluation interleave both arms, which is
what an end-to-end hybrid actually does.

Protocol (one JSON object per line):
  in : {"image": "<path>", "instruction": "Click the 'X' button", "side": 0}
  out: {"x": <norm 0-1000>, "y": <norm 0-1000>, "ms": <float>}  or  {"error": "..."}
"""
import json
import re
import sys
import time

import torch
from PIL import Image
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

MODEL_ID = "Qwen/Qwen3-VL-8B-Instruct"
PROMPT = ("This is a screenshot of a desktop application. Instruction: {ins}\n"
          "Locate where to click. Answer with the target position as two numbers "
          "normalized to 0-1000 (x,y).")


def main():
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
    model = Qwen3VLForConditionalGeneration.from_pretrained(
        MODEL_ID, quantization_config=bnb, device_map={"": 0},
        torch_dtype=torch.float16, attn_implementation="sdpa").eval()
    proc = AutoProcessor.from_pretrained(MODEL_ID)
    print("@@" + json.dumps({"ready": True}), flush=True)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception as e:                                    # noqa: BLE001
            print("@@" + json.dumps({"error": f"bad request: {e}"}), flush=True)
            continue
        if req.get("stop"):
            break
        t0 = time.time()
        try:
            img = Image.open(req["image"]).convert("RGB")
            side = int(req.get("side") or 0)
            if side:
                img = img.resize((side, side), Image.LANCZOS)
            msgs = [{"role": "user", "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": PROMPT.format(ins=req["instruction"])}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=48, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
            nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", raw)]
            if len(nums) < 2:
                print("@@" + json.dumps({"error": "no numbers", "raw": raw[:80],
                                  "ms": (time.time() - t0) * 1000}), flush=True)
                continue
            print("@@" + json.dumps({"x": nums[0], "y": nums[1], "ms": (time.time() - t0) * 1000}), flush=True)
        except Exception as e:                                    # noqa: BLE001
            print("@@" + json.dumps({"error": str(e)[:120]}), flush=True)


if __name__ == "__main__":
    main()
