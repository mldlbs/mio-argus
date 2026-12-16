"""M226 teacher server: Qwen3-VL-8B-Instruct 4-bit semantic candidate selection.

Stdin JSON per line: {"image": path, "instruction": str, "candidates": [{"text":..., "cls":...}], }
Stdout lines: @@{"raw": "...", "ms": ...} or @@{"error": "..."}.
"""
import json
import sys
import time

import torch
from PIL import Image
from transformers import AutoProcessor, BitsAndBytesConfig, Qwen3VLForConditionalGeneration

MODEL_ID = "Qwen/Qwen3-VL-8B-Instruct"
PROMPT_HEAD = (
    "You are choosing one GUI control from a numbered candidate list for a user instruction.\n"
    "Instruction: {ins}\n"
    "Candidates:\n{lines}\n"
    "Reply with ONLY the number of the best candidate."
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
            ins = req["instruction"]
            cands = req["candidates"]
            lines = "\n".join(f"{i + 1}. {c.get('text', '')} [{c.get('cls', '')}]"
                              for i, c in enumerate(cands))
            prompt = PROMPT_HEAD.format(ins=ins, lines=lines)
            img = Image.open(req["image"]).convert("RGB")
            msgs = [{"role": "user", "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": prompt}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=int(req.get("max_new_tokens", 16)),
                                     do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:],
                                    skip_special_tokens=True)[0]
            print("@@" + json.dumps({"raw": raw, "ms": (time.time() - t0) * 1000}), flush=True)
        except Exception as e:
            print("@@" + json.dumps({"error": str(e)[:160], "ms": (time.time() - t0) * 1000}), flush=True)


if __name__ == "__main__":
    main()
