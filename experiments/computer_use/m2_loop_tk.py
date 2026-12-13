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
APP_SCRIPTS = {"m2": APP,
               "m2b": ROOT / "experiments/computer_use/m2b_app.py",
               "m2c": ROOT / "experiments/computer_use/m2c_app.py",
               "m2d": ROOT / "experiments/computer_use/m2d_app.py",
               "m2e": ROOT / "experiments/computer_use/m2e_app.py"}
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
    ap.add_argument("--arm", choices=["script", "model", "florence"], default="script")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--attempts", type=int, default=3)
    ap.add_argument("--head", default="patchmlp")
    ap.add_argument("--res", type=int, default=448)
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/checkpoints/inloop_m1e_mlp.pth"))
    ap.add_argument("--out", default="results/computer_use/m2_tk_results.json")
    ap.add_argument("--labels", default="", help="只跑这些标签（逗号分隔），用于留出评测")
    ap.add_argument("--collect", default="", help="采集模式：把 6 个按钮的示范写到该 json")
    ap.add_argument("--seed", type=int, default=0, help="传给测试应用的布局种子")
    ap.add_argument("--pos", default="120,120", help="应用窗口位置 x,y（默认与训练截图一致）")
    ap.add_argument("--font", type=int, default=-1,
                    help="按钮字体号；-1 = 用应用按标签集自己的默认（采集与评测必须一致，"
                         "2026-12-10 一次误判就是 font 9 vs 14）")
    ap.add_argument("--widgets", default="",
                    help="控件类型（M20 的第二应用用 check）")
    ap.add_argument("--grid", default="", help="CxR，覆盖由标签数推出的网格（M19 几何边界用）")
    ap.add_argument("--jitter", type=int, default=-1,
                    help="两轴抖动上限 px（-1 = 应用默认；5x4 必须用 30，否则行会重叠）")
    ap.add_argument("--skin", default="grid", help="grid|column（由应用校验）")
    ap.add_argument("--sparse", type=int, default=0,
                    help="只画 N 个按钮（M3-w 的候选数实验；0 = 全部）")
    ap.add_argument("--app-script", default="m2", choices=["m2", "m2b", "m2c", "m2d", "m2e"],
                    help="which synthetic program to capture from (m2b = canvas-drawn targets)")
    ap.add_argument("--labelset", default="basic",
                    help="basic|confusable|wide|distinct30|second12（取值由应用校验，这里不重复枚举）")
    args = ap.parse_args()

    STATE.parent.mkdir(parents=True, exist_ok=True)
    app_cmd = [sys.executable, str(APP_SCRIPTS[args.app_script]), str(STATE), "--seed", str(args.seed),
               "--pos", args.pos, "--labelset", args.labelset]
    if args.grid:
        app_cmd += ["--grid", args.grid]
    if args.widgets:
        app_cmd += ["--widgets", args.widgets]
    if args.skin != "grid":
        app_cmd += ["--skin", args.skin]
    if args.sparse:
        app_cmd += ["--sparse", str(args.sparse)]
    if args.font >= 0:
        app_cmd += ["--font", str(args.font)]
    if args.jitter >= 0:
        app_cmd += ["--jitter", str(args.jitter)]
    proc = subprocess.Popen(app_cmd)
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

    if args.collect:
        shots = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode\m2_shots")
        shots.mkdir(parents=True, exist_ok=True)
        png = shots / (time.strftime("tk_%H%M%S") + ".png")
        pyautogui.screenshot(str(png))
        rows = []
        for i, (lab, (x, y)) in enumerate(btns.items()):
            rows.append({"id": f"tkapp:{i:02d}", "screenshot": str(png),
                         "instruction": f"Click the '{lab}' button", "action": "click",
                         "params": {"x": x, "y": y}, "screen": [2560, 1440],
                         "meta": {"app": "tk", "task": "tkapp", "group": "main",
                                  "rect": [x - 60, y - 24, 120, 48]}})
        Path(args.collect).parent.mkdir(parents=True, exist_ok=True)
        Path(args.collect).write_text(json.dumps(rows, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
        print(f"[collect] {args.collect} rows={len(rows)} shot={png.name}")
        try:
            win.close()
        except Exception:
            proc.terminate()
        return 0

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

    elif args.arm == "florence":
        sys.path[:0] = [str(ROOT), str(ROOT / "experiments" / "computer_use")]
        import torch
        from PIL import Image
        from transformers import AutoModelForCausalLM, AutoProcessor
        from finetune_florence_tk import MODEL as F_MODEL, TASK, first_box, phrase_of
        dev = torch.device("cuda")
        f_model = AutoModelForCausalLM.from_pretrained(F_MODEL, trust_remote_code=True,
                                                       torch_dtype=torch.float32)
        f_ck = ROOT / "artifacts/computer_use_inloop/florence_tk/final.pth"
        f_model.load_state_dict(torch.load(f_ck, map_location="cpu"), strict=False)
        f_model.to(dev).eval()
        f_proc = AutoProcessor.from_pretrained(F_MODEL, trust_remote_code=True)
        print(f"[florence] loaded {f_ck.name}")

        def brain(img, instr):
            W, H = img.size
            inputs = f_proc(text=TASK + phrase_of(instr) + " button", images=img,
                            return_tensors="pt").to(dev)
            with torch.no_grad():
                gen = f_model.generate(input_ids=inputs["input_ids"],
                                       pixel_values=inputs["pixel_values"],
                                       max_new_tokens=32, num_beams=3, do_sample=False)
            b = first_box(f_proc.batch_decode(gen, skip_special_tokens=False)[0])
            if b is None:
                return W // 2, H // 2
            return (b[0] + b[2]) / 2 / 1000 * W, (b[1] + b[3]) / 2 / 1000 * H

    rows, ok = [], 0
    targets = ([s.strip() for s in args.labels.split(",") if s.strip()]
               if args.labels else LABELS)
    for t in range(1, args.trials + 1):
        target = targets[(t - 1) % len(targets)]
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
