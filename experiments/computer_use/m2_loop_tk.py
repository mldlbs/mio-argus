"""M2 最小闭环（测试应用）：脚本臂 / 模型臂，验证器 = 应用写出的 JSON。

用法：
    python experiments/computer_use/m2_loop_tk.py --arm script --trials 3
    python experiments/computer_use/m2_loop_tk.py --arm model --head patchmlp --res 448 \
        --ckpt artifacts/checkpoints/inloop_m1e_mlp.pth --trials 3
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import pyautogui
from PIL import Image
from pywinauto import Application, Desktop

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "experiments/computer_use/m2_app.py"
STATE = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode\m2_state.json")
LABELS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot"]


def find_win(timeout=20):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for w in Desktop(backend="uia").windows():
            try:
                if (w.window_text() or "") == "M2 Task App":
                    return w.handle
            except Exception:
                continue
        time.sleep(0.4)
    return None


def wstate():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def wait_buttons(timeout=15):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = wstate()
        if st.get("buttons"):
            return {k: tuple(v) for k, v in st["buttons"].items()}
        time.sleep(0.4)
    return {}


def buttons(win):
    out = {}
    for b in win.descendants(control_type="Button"):
        try:
            t = (b.window_text() or "").strip()
            if t in LABELS:
                r = b.rectangle()
                out[t] = ((r.left + r.right) // 2, (r.top + r.bottom) // 2)
        except Exception:
            continue
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["script", "model"], default="script")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--attempts", type=int, default=3)
    ap.add_argument("--head", default="patchmlp")
    ap.add_argument("--res", type=int, default=448)
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/checkpoints/inloop_m1e_mlp.pth"))
    ap.add_argument("--out", default="results/computer_use/m2_tk_results.json")
    args = ap.parse_args()

    STATE.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen([sys.executable, str(APP), str(STATE)])
    h = find_win()
    if h is None:
        proc.terminate()
        print("[error] 应用窗口没起来")
        return 1
    win = Application(backend="uia").connect(handle=h).window(handle=h)
    import ctypes
    ctypes.windll.user32.SetForegroundWindow(h)
    time.sleep(0.8)
    btns = wait_buttons()
    print(f"[app] 按钮 {len(btns)} 个: {list(btns)}")
    if len(btns) != len(LABELS):
        print("[warn] 按钮坐标未就绪（Tk 的 UIA 不可用，改用应用自报坐标）")

    brain = None
    if args.arm == "model":
        sys.path[:0] = [str(ROOT), str(ROOT / "mio"), str(ROOT / "experiments" / "computer_use")]
        import torch
        from mio_argus import get_image_processor, get_tokenizer
        from grid_model import PatchModelMLP, PatchModel
        dev = torch.device("cuda")
        m = (PatchModelMLP if args.head == "patchmlp" else PatchModel)(
            num_actions=6, freeze_vit=True, freeze_gpt2=True).to(dev)
        m.load_state_dict(torch.load(args.ckpt, map_location=dev), strict=False)
        m.eval()
        tok, proc_i = get_tokenizer(), get_image_processor()

        def brain(img, instr):
            im = img.resize((args.res, args.res))
            px = proc_i(images=im, return_tensors="pt", do_resize=False)["pixel_values"].to(dev)
            enc = tok(instr, return_tensors="pt", truncation=True, max_length=64,
                      padding="max_length")
            with torch.no_grad():
                o = m(px, enc["input_ids"].to(dev), enc["attention_mask"].to(dev))
            c = o["coord_pred"][0].float().cpu().numpy()
            return float(c[0]) * 2560, float(c[1]) * 1440

    rows, ok = [], 0
    for t in range(1, args.trials + 1):
        target = LABELS[(t - 1) % len(LABELS)]
        STATE.write_text(json.dumps({"clicked": None}), encoding="utf-8")
        time.sleep(0.3)
        hit = False
        t0 = time.time()
        for a in range(1, args.attempts + 1):
            if args.arm == "script":
                x, y = btns[target]
            else:
                img = pyautogui.screenshot()
                x, y = brain(img, f"Click the '{target}' button")
            pyautogui.click(x, y)
            time.sleep(0.35)
            st = json.loads(STATE.read_text(encoding="utf-8"))
            if st.get("clicked") == target:
                hit = True
                break
        ok += int(hit)
        rows.append({"trial": t, "target": target, "hit": hit, "attempts": a,
                     "elapsed_s": round(time.time() - t0, 2)})
        print(f"  [{args.arm}] {target}: {'PASS' if hit else 'FAIL'} "
              f"attempts={a} {rows[-1]['elapsed_s']}s")

    payload = {"arm": args.arm, "head": args.head, "res": args.res,
               "trials": args.trials, "success": ok, "rate": ok / args.trials,
               "rows": rows}
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[summary] success {ok}/{args.trials} = {ok/args.trials:.2f}")
    print(f"[out] {out}")

    try:
        win.close()
    except Exception:
        proc.terminate()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
