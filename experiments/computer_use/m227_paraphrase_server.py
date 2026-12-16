"""M227 teacher paraphrase generation server (Qwen3-VL-8B-Instruct 4-bit).

Stdin JSON per line: {"image": path, "label": str, "n": 6, "max_new_tokens": 180}
Stdout: @@{"raw": "...", "ms": ...} or @@{"error": "..."}.
"""
import json
import sys
import time

import torch
from PIL import Image
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

MODEL_ID = "Qwen/Qwen3-VL-8B-Instruct"
PROMPT = (
    'You are helping create diverse natural-language requests for a QGIS GUI control titled "{label}". '
    "Write {n} short user instructions that mean this control, using varied wording. "
    "Avoid repeating the exact title phrase if possible. One per line, no numbering, no quotes."
)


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
        except Exception as e:
            print("@@" + json.dumps({"error": f"bad request: {e}"}), flush=True)
            continue
        if req.get("stop"):
            break
        t0 = time.time()
        try:
            prompt = PROMPT.format(label=req["label"], n=int(req.get("n", 6)))
            img = Image.open(req["image"]).convert("RGB")
            msgs = [{"role": "user", "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": prompt}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=int(req.get("max_new_tokens", 180)),
                                     do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:],
                                    skip_special_tokens=True)[0]
            print("@@" + json.dumps({"raw": raw, "ms": (time.time() - t0) * 1000}), flush=True)
        except Exception as e:
            print("@@" + json.dumps({"error": str(e)[:160], "ms": (time.time() - t0) * 1000}), flush=True)


if __name__ == "__main__":
    main()
