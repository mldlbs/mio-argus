"""M3-e2: online state-changing H-curve with a NEW app instance per trial.

Fixes the round-1 design flaw (the old loop cycled targets from the sequence, so H=1 always
tested the same label). Here every trial restarts the app with a new seed, so each cell covers
different labels and layouts.

Arms: florence (232M, 768, run under artifacts/audit_env) / qwen3vl (8B, optional --side).
Prereg: results/paper/M3E_PREREG.md
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "experiments/computer_use/m2_app.py"
STATE = ROOT / "artifacts/computer_use_inloop/m3e_state.json"


def wait_state(path, timeout=25):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
            if d.get("buttons") and d.get("seq"):
                return d
        except Exception:                                      # noqa: BLE001
            pass
        time.sleep(0.2)
    return None


def start_app(seed, horizon, labelset, pos="120,120"):
    STATE.write_text("{}", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, str(APP), str(STATE), "--seed", str(seed),
                             "--seq", str(horizon), "--labelset", labelset, "--quiet-header",
                             "--pos", pos])
    st = wait_state(STATE)
    if st is None:
        proc.terminate()
        return None, None
    import ctypes
    from pywinauto import Desktop
    wins = Desktop(backend="uia").windows(title="M2 Task App")
    if wins:
        h = wins[0].handle
        ctypes.windll.user32.SetForegroundWindow(h)
        # 把窗口强制放到 pos：窗口管理器的摆放并不总是等于 --pos 的请求。
        # 2026-12-10 发现同一 seed 重采时坐标整齐偏 (−26,−14)，而裁剪是相对窗口算的，
        # 所以这里显式对齐，避免"数据几何 / 评测几何"不一致。
        px, py = (int(v) for v in pos.split(","))
        SWP_NOSIZE, SWP_NOZORDER = 0x0001, 0x0004
        ctypes.windll.user32.SetWindowPos(h, 0, px, py, 0, 0, SWP_NOSIZE | SWP_NOZORDER)
        time.sleep(0.4)
        st = wait_state(STATE) or st        # 位置变了要重读按钮坐标
        r = wins[0].rectangle()
        origin = (r.left, r.top)
    else:
        origin = None
    time.sleep(0.6)
    return proc, st, origin


def make_brain(arm, ckpt, side, crop=None, crop_box=None):
    """crop_box: optional 1-element list; when set, the current crop is read from it per call
    (used by --crop-follow, where each trial's window sits at a slightly different origin)."""
    import torch
    if arm == "florence":
        from transformers import AutoModelForCausalLM, AutoProcessor
        sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
        from finetune_florence_tk import MODEL as F_MODEL, TASK, first_box, phrase_of
        model = AutoModelForCausalLM.from_pretrained(F_MODEL, trust_remote_code=True,
                                                     torch_dtype=torch.float32)
        model.load_state_dict(torch.load(ckpt, map_location="cpu"), strict=False)
        model.to("cuda").eval()
        proc = AutoProcessor.from_pretrained(F_MODEL, trust_remote_code=True)

        def brain(img, instr):
            c = crop_box[0] if crop_box is not None else crop
            if c:
                cx0, cy0, cw, ch = c
                feed = img.crop((cx0, cy0, cx0 + cw, cy0 + ch))
            else:
                feed = img
            W, H = feed.size
            inputs = proc(text=TASK + phrase_of(instr) + " button", images=feed,
                          return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(input_ids=inputs["input_ids"],
                                     pixel_values=inputs["pixel_values"],
                                     max_new_tokens=24, num_beams=3, do_sample=False)
            b = first_box(proc.batch_decode(gen, skip_special_tokens=False)[0])
            if b is None:
                return img.size[0] // 2, img.size[1] // 2
            dx = (b[0] + b[2]) / 2 / 1000 * W
            dy = (b[1] + b[3]) / 2 / 1000 * H
            if c:
                return c[0] + dx, c[1] + dy
            return dx, dy
        return brain

    if arm == "qwen3vl":
        import re
        from PIL import Image
        from transformers import AutoProcessor, Qwen3VLForConditionalGeneration, BitsAndBytesConfig
        bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                 bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
        model = Qwen3VLForConditionalGeneration.from_pretrained(
            "Qwen/Qwen3-VL-8B-Instruct", quantization_config=bnb, device_map={"": 0},
            torch_dtype=torch.float16, attn_implementation="sdpa").eval()
        proc = AutoProcessor.from_pretrained("Qwen/Qwen3-VL-8B-Instruct")
        prompt = ("This is a screenshot of a desktop application. Instruction: {ins}\n"
                  "Locate where to click. Answer with the target position as two numbers "
                  "normalized to 0-1000 (x,y).")

        def brain(img, instr):
            W, H = img.size
            im = img.resize((side, side), Image.LANCZOS) if side else img
            msgs = [{"role": "user", "content": [
                {"type": "image", "image": im},
                {"type": "text", "text": prompt.format(ins=instr)}]}]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = proc(text=[text], images=[im], return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = model.generate(**inputs, max_new_tokens=48, do_sample=False)
            raw = proc.batch_decode(gen[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
            nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", raw)]
            if len(nums) < 2:
                return W // 2, H // 2
            return nums[0] / 1000 * W, nums[1] / 1000 * H
        return brain

    raise SystemExit(f"unknown arm {arm}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["florence", "qwen3vl"], required=True)
    ap.add_argument("--horizon", type=int, required=True)
    ap.add_argument("--trials", type=int, default=6)
    ap.add_argument("--seed", type=int, default=100, help="base seed; trial i uses seed+i")
    ap.add_argument("--labelset", default="confusable")
    ap.add_argument("--side", type=int, default=0)
    ap.add_argument("--crop", default="", help="窗口裁剪 x,y,w,h（屏幕坐标，florence 臂）")
    ap.add_argument("--crop-follow", action="store_true",
                    help="每个 trial 按该 trial 的窗口位置重新居中裁剪（尺寸取 --crop 的 w,h）；"
                         "训练用 --crop-follow 时评测必须同样处理，否则几何对不上")
    ap.add_argument("--pos", default="120,120", help="应用窗口位置（须与 --crop 对应）")
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/computer_use_inloop/florence_tk_hard/final.pth"))
    ap.add_argument("--out", default="results/computer_use/m3e2_online.json")
    args = ap.parse_args()

    import pyautogui
    crop = tuple(int(v) for v in args.crop.split(",")) if args.crop else None
    follow = [None] if args.crop_follow else None
    if follow is not None and not crop:
        ap.error("--crop-follow 需要 --crop x,y,w,h 给出裁剪尺寸")
    brain = make_brain(args.arm, args.ckpt, args.side,
                       None if follow is not None else crop, follow)

    rows, ok = [], 0
    for t in range(args.trials):
        seed = args.seed + t
        proc, st, origin = start_app(seed, args.horizon, args.labelset, args.pos)
        if st is None:
            print(f"  trial {t+1}: app failed to start (seed {seed})", flush=True)
            continue
        seq = st["seq"]
        buttons = st["buttons"]
        if follow is not None:
            xs = [p[0] for p in buttons.values()]
            ys = [p[1] for p in buttons.values()]
            cw, ch = crop[2], crop[3]
            cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
            follow[0] = (int(round(cx - cw / 2.0)), int(round(cy - ch / 2.0)), cw, ch)
        steps, hit = [], False
        for step, target in enumerate(seq, 1):
            img = pyautogui.screenshot()
            x, y = brain(img, f"Click the '{target}' button")
            pyautogui.click(x, y)
            # 注册确认：点击后轮询应用状态，而非固定 sleep 0.45s。
            # 2026-12-10 发现 3/36 个 trial 的点击落在按钮中心却没被记成点击（纯仪器损失）。
            good, waited, retried = False, 0.0, False
            for attempt in range(2):
                for _ in range(6):
                    time.sleep(0.25)
                    waited += 0.25
                    cur = json.loads(STATE.read_text(encoding="utf-8"))
                    if cur.get("clicks", []) == seq[:step]:
                        good = True
                        break
                if good:
                    break
                if attempt == 0:
                    retried = True
                    pyautogui.click(x, y)      # 同一点重试一次
            truth = buttons.get(target)
            steps.append({"target": target, "xy": [round(x), round(y)], "truth": truth,
                          "ok": good, "waited_s": round(waited, 2), "retried": retried})
            if not good:
                break
            if step == len(seq):
                hit = True
        ok += int(hit)
        rows.append({"trial": t + 1, "seed": seed, "seq": seq, "hit": hit, "steps": steps,
                     "window_origin": list(origin) if origin else None,
                     "crop": list(follow[0]) if follow is not None else (list(crop) if crop else None)})
        print(f"  [{args.arm} H={args.horizon}] seed {seed}: {'PASS' if hit else 'FAIL'} "
              f"{sum(s['ok'] for s in steps)}/{len(seq)}", flush=True)
        try:
            proc.terminate()
        except Exception:                                      # noqa: BLE001
            pass
        time.sleep(0.3)

    payload = {"arm": args.arm, "horizon": args.horizon, "trials": args.trials,
               "side": args.side, "success": ok, "rate": ok / max(args.trials, 1), "rows": rows,
               "crop": list(crop) if crop else None, "crop_follow": bool(args.crop_follow),
               "labelset": args.labelset, "ckpt": str(args.ckpt)}
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if out.exists():
        existing = json.loads(out.read_text(encoding="utf-8")).get("runs", [])
    out.write_text(json.dumps({"runs": existing + [payload]}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"[summary] {args.arm} H={args.horizon}: {ok}/{args.trials}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
