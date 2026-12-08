"""M2-u: long-horizon click sequences (H = 1/2/4) on the Tk app, for 10^8 vs 10^10 arms.

App: m2_app.py --seq N draws a target sequence and shows it in the window
     ("Task: click Alpha -> Charlie"); clicks must arrive in that order.

Arms:
  script   ground-truth coordinates (sanity check of the harness)
  florence fine-tuned Florence-2-base 232M (run inside artifacts/audit_env)
  qwen3vl  Qwen3-VL-8B 4-bit (run in the main env)

Per-step instruction is given to the arm (a planner supplies it); the horizon is
therefore testing closed-loop drift, not instruction parsing.

Prereg: results/paper/M2U_PREREG.md
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "experiments/computer_use/m2_app.py"
STATE = ROOT / "artifacts/computer_use_inloop/m2_seq_state.json"
LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]


def wait_state(path, timeout=20):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if path.exists():
            try:
                d = json.loads(path.read_text(encoding="utf-8"))
                if d.get("buttons"):
                    return d
            except Exception:                                  # noqa: BLE001
                pass
        time.sleep(0.2)
    return None


def make_brain(arm, ckpt):
    if arm == "script":
        return None
    import torch
    from PIL import Image
    if arm == "florence":
        from transformers import AutoModelForCausalLM, AutoProcessor
        sys.path[:0] = [str(ROOT / "experiments" / "computer_use")]
        from finetune_florence_tk import MODEL as F_MODEL, TASK, first_box, phrase_of
        model = AutoModelForCausalLM.from_pretrained(F_MODEL, trust_remote_code=True,
                                                     torch_dtype=torch.float32)
        model.load_state_dict(torch.load(ckpt, map_location="cpu"), strict=False)
        model.to("cuda").eval()
        proc = AutoProcessor.from_pretrained(F_MODEL, trust_remote_code=True)

        def brain(img, instr):
            W, H = img.size
            inputs = proc(text=TASK + phrase_of(instr) + " button", images=img,
                          return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(input_ids=inputs["input_ids"],
                                     pixel_values=inputs["pixel_values"],
                                     max_new_tokens=32, num_beams=3, do_sample=False)
            b = first_box(proc.batch_decode(gen, skip_special_tokens=False)[0])
            if b is None:
                return W // 2, H // 2
            return (b[0] + b[2]) / 2 / 1000 * W, (b[1] + b[3]) / 2 / 1000 * H
        return brain

    if arm == "qwen3vl":
        from transformers import AutoProcessor, Qwen3VLForConditionalGeneration, BitsAndBytesConfig
        bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                 bnb_4bit_compute_dtype=torch.float16,
                                 bnb_4bit_use_double_quant=True)
        model = Qwen3VLForConditionalGeneration.from_pretrained(
            "Qwen/Qwen3-VL-8B-Instruct", quantization_config=bnb, device_map={"": 0},
            torch_dtype=torch.float16, attn_implementation="sdpa").eval()
        proc = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-8B-Instruct")
        prompt = ("This is a screenshot of a desktop application with labeled buttons. "
                  "Instruction: {ins}\nLocate where to click. Answer with the target "
                  "position as two numbers normalized to 0-1000 (x,y), where (0,0) is "
                  "the top-left of THIS image.")

        def brain(img, instr):
            import re
            W, H = img.size
            if args.side:
                img = img.resize((args.side, args.side), Image.LANCZOS)
            msgs = [{"role": "user", "content": [
                {"type": "image", "image": img},
                {"type": "text", "text": prompt.format(ins=instr)}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[img], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=48, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:],
                                    skip_special_tokens=True)[0]
            nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", raw)]
            if len(nums) < 2:
                return W // 2, H // 2
            return nums[0] / 1000 * W, nums[1] / 1000 * H
        return brain

    raise SystemExit(f"unknown arm {arm}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["script", "florence", "qwen3vl"], default="script")
    ap.add_argument("--horizon", type=int, default=1)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--seed", type=int, default=31)
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/computer_use_inloop/florence_tk/final.pth"))
    ap.add_argument("--out", default="results/computer_use/m2u_seq.json")
    ap.add_argument("--labelset", default="basic", choices=["basic", "confusable", "wide"])
    ap.add_argument("--side", type=int, default=0,
                    help=">0 时把截图缩到该边长再喂（用于把大模型压到同量级预算）")
    ap.add_argument("--font", type=int, default=0, help="0 = 让应用按 labelset 选默认字号")
    args = ap.parse_args()

    import pyautogui
    from pywinauto import Application

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text("{}", encoding="utf-8")
    app_args = [sys.executable, str(APP), str(STATE), "--seed", str(args.seed),
                "--seq", str(args.horizon), "--labelset", args.labelset, "--quiet-header"]
    if args.font:
        app_args += ["--font", str(args.font)]
    proc = subprocess.Popen(app_args)
    st = wait_state(STATE, timeout=25)
    if st is None:
        proc.terminate()
        print("[error] app did not publish state")
        return 1
    hwnd = None
    try:
        hwnd = int(st.get("hwnd") or 0) or None
    except Exception:                                          # noqa: BLE001
        hwnd = None
    import ctypes
    from pywinauto import Desktop
    wins = Desktop(backend="uia").windows(title="M2 Task App")
    if wins:
        ctypes.windll.user32.SetForegroundWindow(wins[0].handle)
    time.sleep(0.8)

    brain = make_brain(args.arm, args.ckpt)
    buttons = st["buttons"]
    seq = st.get("seq") or []

    rows, ok = [], 0
    for t in range(1, args.trials + 1):
        # 每次 trial 前等应用把上一次的 clicks 清空（应用在完成后 2.5s 自动重置）
        deadline = time.time() + 8
        while time.time() < deadline:
            cur = json.loads(STATE.read_text(encoding="utf-8"))
            if not cur.get("clicks"):
                break
            time.sleep(0.3)
        else:
            print(f"  [warn] trial {t}: clicks did not reset")
        t0 = time.time()
        step_log, hit = [], False
        for step, target in enumerate(seq, 1):
            ts = time.time()
            if args.arm == "script":
                x, y = buttons[target]
            else:
                img = pyautogui.screenshot()
                x, y = brain(img, f"Click the '{target}' button")
            pyautogui.click(x, y)
            time.sleep(0.45)
            cur = json.loads(STATE.read_text(encoding="utf-8"))
            clicks = cur.get("clicks", [])
            good = clicks == seq[:step]
            step_log.append({"target": target, "xy": [round(x), round(y)], "ok": good,
                             "step_s": round(time.time() - ts, 2)})
            if not good:
                break
            if step == len(seq):
                hit = True
        ok += int(hit)
        rows.append({"trial": t, "hit": hit, "steps": step_log,
                     "elapsed_s": round(time.time() - t0, 2)})
        print(f"  [{args.arm} H={args.horizon}] trial {t}: {'PASS' if hit else 'FAIL'} "
              f"{sum(s['ok'] for s in step_log)}/{len(seq)} steps {rows[-1]['elapsed_s']}s")

    payload = {"arm": args.arm, "horizon": args.horizon, "trials": args.trials,
               "seed": args.seed, "success": ok, "rate": ok / args.trials, "rows": rows}
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if out.exists():
        existing = json.loads(out.read_text(encoding="utf-8")).get("runs", [])
    out.write_text(json.dumps({"runs": existing + [payload]}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"[summary] H={args.horizon} {args.arm}: {ok}/{args.trials} = {ok / args.trials:.2f}")
    try:
        proc.terminate()
    except Exception:                                          # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
