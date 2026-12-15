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
APP_SCRIPTS = {"m2": APP,
               "m2b": ROOT / "experiments/computer_use/m2b_app.py",
               "m2c": ROOT / "experiments/computer_use/m2c_app.py",
               "m2d": ROOT / "experiments/computer_use/m2d_app.py",
               "m2e": ROOT / "experiments/computer_use/m2e_app.py"}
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


def grab_rect(box):
    """Copy just `box` (x, y, w, h) from the desktop DC into a PIL image via BitBlt."""
    import ctypes
    from ctypes import wintypes
    from PIL import Image

    x, y, w, h = (int(v) for v in box)
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

    user32.GetDC.restype = wintypes.HDC
    user32.GetDC.argtypes = [wintypes.HWND]
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    gdi32.CreateCompatibleDC.restype = wintypes.HDC
    gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
    gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.BitBlt.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                             wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD]
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    gdi32.DeleteDC.argtypes = [wintypes.HDC]

    class BMIH(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                    ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                    ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                    ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                    ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]

    class BMI(ctypes.Structure):
        _fields_ = [("bmiHeader", BMIH), ("bmiColors", wintypes.DWORD * 3)]

    hdc_screen = user32.GetDC(None)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
    hbmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
    old = gdi32.SelectObject(hdc_mem, hbmp)
    SRCCOPY = 0x00CC0020
    if not gdi32.BitBlt(hdc_mem, 0, 0, w, h, hdc_screen, x, y, SRCCOPY):
        raise OSError("BitBlt failed")
    bmi = BMI()
    bmi.bmiHeader.biSize = ctypes.sizeof(BMIH)
    bmi.bmiHeader.biWidth = w
    bmi.bmiHeader.biHeight = -h            # negative = top-down, so no vertical flip
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0        # BI_RGB
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
                                ctypes.c_void_p, ctypes.POINTER(BMI), wintypes.UINT]
    n = gdi32.GetDIBits(hdc_mem, hbmp, 0, h, buf, ctypes.byref(bmi), 0)
    gdi32.SelectObject(hdc_mem, old)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(None, hdc_screen)
    if n != h:
        raise OSError(f"GetDIBits returned {n}/{h} lines")
    return Image.frombuffer("RGB", (w, h), buf, "raw", "BGRX", 0, 1)


def safe_screenshot(tries=5, pause=1.0, region=None):
    """pyautogui raises OSError('screen grab failed') when the session is locked or the display sleeps."""
    import pyautogui
    last = None
    for _ in range(tries):
        try:
            return pyautogui.screenshot(region=region) if region else pyautogui.screenshot()
        except Exception as e:                                    # noqa: BLE001
            last = e
            time.sleep(pause)
    raise SystemExit(f"[abort] screen grab failed {tries} times ({last}); "
                     f"GUI evaluation needs an unlocked, awake desktop session")


APP_SELECTED = [None]


def start_app(seed, horizon, labelset, pos="120,120", app_extra=None):
    STATE.write_text("{}", encoding="utf-8")
    cmd = [sys.executable, str(APP_SELECTED[0] or APP), str(STATE), "--seed", str(seed),
           "--seq", str(horizon), "--labelset", labelset, "--quiet-header", "--pos", pos]
    if app_extra:
        cmd += list(app_extra)
    proc = subprocess.Popen(cmd)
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


def make_brain(arm, ckpt, side, crop=None, crop_box=None, route=False, res=0, ntok=24,
               pre_cropped=False, dtype="fp32", fast_preprocess=False, cudnn_benchmark=False, warmup=0):
    """crop_box: optional 1-element list; when set, the current crop is read from it per call
    (used by --crop-follow, where each trial's window sits at a slightly different origin).
    route=True returns (x, y, mean_logprob) instead of (x, y, None).
    fast_preprocess=True replaces the CPU CLIPImageProcessor resize+normalize with a GPU torch bicubic path
    (M110: 33.6 -> 2.35 ms, output boxes identical 12/12, 0.00 px).
    cudnn_benchmark=True enables torch.backends.cudnn.benchmark (M109: +5.4%, boxes identical 12/12).
    warmup>0 runs that many generate calls on a dummy frame before the first trial (both arms same in M133)."""
    import torch
    if arm == "florence":
        from transformers import AutoModelForCausalLM, AutoProcessor
        sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
        from finetune_florence_tk import MODEL as F_MODEL, TASK, first_box, phrase_of
        model = AutoModelForCausalLM.from_pretrained(F_MODEL, trust_remote_code=True,
                                                     torch_dtype={"fp16": torch.float16, "bf16": torch.bfloat16}.get(dtype, torch.float32))
        model.load_state_dict(torch.load(ckpt, map_location="cpu"), strict=False)
        model.to("cuda").eval()
        if cudnn_benchmark:
            torch.backends.cudnn.benchmark = True
            print("[cudnn] benchmark=True enabled", flush=True)
        proc = AutoProcessor.from_pretrained(F_MODEL, trust_remote_code=True)
        if res:
            proc.image_processor.size = {"height": int(res), "width": int(res)}
            print(f"[res] processor input set to {res}x{res}", flush=True)
        _mean = _std = None
        if fast_preprocess:
            import numpy as np
            import torch.nn.functional as _F
            _mean = torch.tensor(proc.image_processor.image_mean, device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
            _std = torch.tensor(proc.image_processor.image_std, device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
            print("[fast-preprocess] GPU torch bicubic resize+normalize enabled", flush=True)

        def brain(img, instr, crop_override=None):
            c = crop_override if crop_override is not None else (crop_box[0] if crop_box is not None else crop)
            if c and not pre_cropped:
                cx0, cy0, cw, ch = c
                feed = img.crop((cx0, cy0, cx0 + cw, cy0 + ch))
            else:
                feed = img
            W, H = feed.size
            if fast_preprocess:
                txt = proc._construct_prompts([TASK + phrase_of(instr) + " button"])
                tok = proc.tokenizer(txt, return_tensors="pt")
                sz = proc.image_processor.size
                th = int(sz.get("height", 768)) if isinstance(sz, dict) else (int(sz[0]) if isinstance(sz, (list, tuple)) else int(sz))
                tw = int(sz.get("width", 768)) if isinstance(sz, dict) else (int(sz[1]) if isinstance(sz, (list, tuple)) else int(sz))
                arr = np.asarray(feed, dtype=np.uint8)
                t = torch.from_numpy(arr).to("cuda").permute(2, 0, 1).unsqueeze(0).float().div_(255.0)
                t = _F.interpolate(t, size=(th, tw), mode="bicubic", align_corners=False, antialias=True)
                t = (t - _mean) / _std
                inputs = {"input_ids": tok["input_ids"].to("cuda"), "pixel_values": t}
            else:
                inputs = proc(text=TASK + phrase_of(instr) + " button", images=feed,
                              return_tensors="pt").to("cuda")
            if dtype != "fp32":
                _d = torch.float16 if dtype == "fp16" else torch.bfloat16
                inputs["pixel_values"] = inputs["pixel_values"].to(_d)
            lp = None
            with torch.no_grad():
                if route:
                    out = model.generate(input_ids=inputs["input_ids"],
                                         pixel_values=inputs["pixel_values"],
                                         max_new_tokens=ntok, num_beams=1, do_sample=False,
                                         output_scores=True, return_dict_in_generate=True)
                    txt = proc.batch_decode(out.sequences, skip_special_tokens=False)[0]
                    scores = torch.stack(out.scores).float()
                    ids = out.sequences[0, -len(out.scores):]
                    logp = torch.log_softmax(scores[:, 0, :], dim=-1)
                    lp = float(logp[torch.arange(len(ids)), ids].mean())
                else:
                    gen = model.generate(input_ids=inputs["input_ids"],
                                         pixel_values=inputs["pixel_values"],
                                         max_new_tokens=ntok, num_beams=3, do_sample=False)
                    txt = proc.batch_decode(gen, skip_special_tokens=False)[0]
            b = first_box(txt)
            if b is None:
                return img.size[0] // 2, img.size[1] // 2, lp
            dx = (b[0] + b[2]) / 2 / 1000 * W
            dy = (b[1] + b[3]) / 2 / 1000 * H
            if c:
                return c[0] + dx, c[1] + dy, lp
            return dx, dy, lp
        if warmup:
            from PIL import Image as _PILImage
            _dummy = _PILImage.new("RGB", (2000, 1200))
            for _ in range(int(warmup)):
                brain(_dummy, "Click the 'Accept' button")
            print(f"[warmup] {int(warmup)} generate calls done", flush=True)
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
                return W // 2, H // 2, None
            return nums[0] / 1000 * W, nums[1] / 1000 * H, None
        return brain

    raise SystemExit(f"unknown arm {arm}")


class SlowArm:
    """Qwen3-VL behind a subprocess: the two arms need different transformers versions."""

    def __init__(self, python_exe, side=0):
        self.python = python_exe
        self.side = side
        self.p = None

    def _read(self):
        """Skip library chatter on stdout; protocol lines are prefixed with @@."""
        while True:
            line = self.p.stdout.readline()
            if not line:
                return None
            if line.startswith("@@"):
                try:
                    return json.loads(line[2:])
                except Exception:                                  # noqa: BLE001
                    continue

    def start(self):
        if self.p is not None:
            return
        self.p = subprocess.Popen(
            [self.python, str(ROOT / "experiments" / "computer_use" / "slow_arm_server.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", bufsize=1)
        d = self._read()
        if not d or not d.get("ready"):
            raise SystemExit(f"slow arm failed to start: {d}")

    def ask(self, image_path, instruction):
        self.start()
        self.p.stdin.write(json.dumps({"image": str(image_path), "instruction": instruction,
                                       "side": self.side}) + "\n")
        self.p.stdin.flush()
        d = self._read()
        if not d or "error" in d:
            return None, None, (d or {}).get("ms", 0.0)
        return d["x"], d["y"], d.get("ms", 0.0)

    def stop(self):
        if self.p is not None:
            try:
                self.p.stdin.write(json.dumps({"stop": True}) + "\n")
                self.p.stdin.flush()
            except Exception:
                pass
            self.p.terminate()
            self.p = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["florence", "qwen3vl"], required=True)
    ap.add_argument("--app-jitter", type=int, default=-1,
                    help="max jitter in px on both axes (-1 = app default; 5x4 needs 30)")
    ap.add_argument("--app-extra", default="",
                    help="extra raw args for the app, space separated (escape hatch)")
    ap.add_argument("--app-affordance", type=int, default=0,
                    help="m2e only: 1 = targets get bold + outline + pale fill")
    ap.add_argument("--app-distract", default="", choices=["", "near", "other", "none"],
                    help="m2e only: which distractors to draw (near=superstrings, other=unrelated, none=absent)")
    ap.add_argument("--app-palette", default="", choices=["", "dark", "light"],
                    help="m2b only: dark or light shell, to separate program from value range")
    ap.add_argument("--app-script", default="m2", choices=["m2", "m2b", "m2c", "m2d", "m2e"],
                    help="which synthetic program to drive (m2b = second program, canvas-drawn targets)")
    ap.add_argument("--app-seq-repeat", type=int, default=0,
                    help="allow horizon > label count by sampling consecutive permutations")
    ap.add_argument("--horizon", type=int, required=True)
    ap.add_argument("--trials", type=int, default=6)
    ap.add_argument("--seed", type=int, default=100, help="base seed; trial i uses seed+i")
    ap.add_argument("--labelset", default="confusable")
    ap.add_argument("--fast-preprocess", type=int, default=0,
                    help="1 = GPU torch bicubic resize+normalize instead of CPU CLIPImageProcessor (M110)")
    ap.add_argument("--cudnn-benchmark", type=int, default=0,
                    help="1 = torch.backends.cudnn.benchmark = True (M109: +5.4%, boxes identical)")
    ap.add_argument("--warmup", type=int, default=0,
                    help="number of dummy generate calls before the first trial (both arms same)")
    ap.add_argument("--dtype", default="fp32", choices=["fp32", "fp16", "bf16"],
                    help="florence arm load precision; fp32 is the historical default")
    ap.add_argument("--crop-dy", type=int, default=0,
                    help="shift each trial's crop origin down by N px (grid sits higher, smaller ny)")
    ap.add_argument("--two-crop", type=int, default=0,
                    help="shift the crop origin by N px, predict again, and record the distance (measurement only)")
    ap.add_argument("--capture", default="full", choices=["full", "region", "bitblt"],
                    help="region = grab only the crop box instead of the whole screen")
    ap.add_argument("--max-new-tokens", type=int, default=24,
                    help="florence arm: generation budget (a box needs ~8; 24 is the default)")
    ap.add_argument("--res", type=int, default=0,
                    help="florence arm: processor input square size (0 = model default 768)")
    ap.add_argument("--side", type=int, default=0)
    ap.add_argument("--crop", default="", help="窗口裁剪 x,y,w,h（屏幕坐标，florence 臂）")
    ap.add_argument("--crop-follow", action="store_true",
                    help="每个 trial 按该 trial 的窗口位置重新居中裁剪（尺寸取 --crop 的 w,h）；"
                         "训练用 --crop-follow 时评测必须同样处理，否则几何对不上")
    ap.add_argument("--pos", default="120,120", help="应用窗口位置（须与 --crop 对应）")
    ap.add_argument("--app-grid", default="", help="传给应用的 --grid CxR（应用 #2/几何实验用）")
    ap.add_argument("--app-widgets", default="", help="传给应用的 --widgets button|check")
    ap.add_argument("--app-skin", default="", help="传给应用的 --skin grid|column")
    ap.add_argument("--ckpt", default=str(ROOT / "artifacts/computer_use_inloop/florence_tk_hard/final.pth"))
    ap.add_argument("--policy", default="fast", choices=["fast", "fast1", "hybrid", "slow"],
                    help="fast = 只跑快臂(beams=3)；fast1 = 快臂 beams=1（与 hybrid 同解码器，用于隔离路由）；"
                         "hybrid = fast1 + 低置信转慢臂；slow = 每步都问慢臂")
    ap.add_argument("--route-threshold", type=float, default=-0.50,
                    help="混合策略的接受阈值（快臂逐 token 平均 logprob）")
    ap.add_argument("--slow-crop", action="store_true",
                    help="送给慢臂的图也用同一个裁剪框（等输入预算对照）")
    ap.add_argument("--slow-python", default="python",
                    help="跑慢臂子进程的解释器（主环境，含 Qwen3-VL 需要的 transformers）")
    ap.add_argument("--out", default="results/computer_use/m3e2_online.json")
    args = ap.parse_args()

    import pyautogui
    crop = tuple(int(v) for v in args.crop.split(",")) if args.crop else None
    follow = [None] if args.crop_follow else None
    if follow is not None and not crop:
        ap.error("--crop-follow 需要 --crop x,y,w,h 给出裁剪尺寸")

    # 开跑前自检：桌面是否可用。省得模型加载完、跑了几十分钟才发现抓不到屏。
    try:
        probe = safe_screenshot(tries=3, pause=2.0)
        print(f"[probe] session OK {probe.size}", flush=True)
    except SystemExit as e:
        print(str(e) + "\n[probe] run the session check first: python -c \"import pyautogui; pyautogui.screenshot()\"",
              flush=True)
        return 3

    slow = None
    if args.policy == "slow":
        brain = None
        slow = SlowArm(args.slow_python, args.side)
    else:
        brain = make_brain(args.arm, args.ckpt, args.side,
                           None if follow is not None else crop, follow,
                           route=(args.policy in ("hybrid", "fast1")), res=getattr(args, "res", 0),
                           ntok=getattr(args, "max_new_tokens", 24),
                           pre_cropped=(args.capture in ("region", "bitblt")),
                           dtype=args.dtype, fast_preprocess=bool(args.fast_preprocess),
                           cudnn_benchmark=bool(args.cudnn_benchmark), warmup=int(args.warmup))
        if args.policy == "hybrid":
            slow = SlowArm(args.slow_python, args.side)

    APP_SELECTED[0] = APP_SCRIPTS[args.app_script]
    rows, ok = [], 0
    start_fail = 0
    for t in range(args.trials):
        seed = args.seed + t
        app_extra = []
        if getattr(args, "app_seq_repeat", 0):
            app_extra += ["--seq-repeat"]
        if args.app_grid:
            app_extra += ["--grid", args.app_grid]
        if getattr(args, "app_jitter", -1) >= 0:
            app_extra += ["--jitter", str(args.app_jitter)]
        if getattr(args, "app_extra", ""):
            app_extra += args.app_extra.split()
        if getattr(args, "app_affordance", 0):
            app_extra += ["--affordance", str(args.app_affordance)]
        if getattr(args, "app_distract", ""):
            app_extra += ["--distract", args.app_distract]
        if getattr(args, "app_palette", ""):
            app_extra += ["--palette", args.app_palette]
        if args.app_widgets:
            app_extra += ["--widgets", args.app_widgets]
        if args.app_skin:
            app_extra += ["--skin", args.app_skin]
        proc, st, origin = start_app(seed, args.horizon, args.labelset, args.pos, app_extra)
        if st is None:
            start_fail += 1
            print(f"  trial {t+1}: app failed to start (seed {seed}) [{start_fail}/3]", flush=True)
            if start_fail >= 3:
                raise SystemExit("[abort] 连续 3 个 trial 起不来：多半是桌面不可用或窗口被挡；"
                                 "先跑会话自检，别让它空转")
            continue
        seq = st["seq"]
        buttons = st["buttons"]
        if follow is not None:
            xs = [p[0] for p in buttons.values()]
            ys = [p[1] for p in buttons.values()]
            cw, ch = crop[2], crop[3]
            cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
            follow[0] = (int(round(cx - cw / 2.0)),
                         int(round(cy - ch / 2.0)) + int(getattr(args, "crop_dy", 0)), cw, ch)
        steps, hit = [], False
        for step, target in enumerate(seq, 1):
            t_step = time.time()
            try:
                if args.capture == "region":
                    box = (follow[0] if (follow is not None and follow[0]) else crop)
                    img = safe_screenshot(region=tuple(int(v) for v in box)) if box else safe_screenshot()
                elif args.capture == "bitblt":
                    box = (follow[0] if (follow is not None and follow[0]) else crop)
                    img = grab_rect(box) if box else safe_screenshot()
                else:
                    img = safe_screenshot()
            except SystemExit:
                try:
                    proc.terminate()          # 不要留下孤儿窗口
                except Exception:                                 # noqa: BLE001
                    pass
                raise
            instr = f"Click the '{target}' button"
            lp, used = None, "fast"
            if brain is not None:
                x, y, lp = brain(img, instr)
            if slow is not None and (brain is None or lp is None or lp < args.route_threshold):
                shot = ROOT / "artifacts/computer_use_inloop" / "_route_shot.png"
                shot.parent.mkdir(parents=True, exist_ok=True)
                send = img
                if args.slow_crop and follow is not None and follow[0]:
                    b = follow[0]
                    send = img.crop((b[0], b[1], b[0] + b[2], b[1] + b[3]))
                send.save(shot)
                sx, sy, sms = slow.ask(shot, instr)
                if sx is not None:
                    if args.slow_crop and follow is not None and follow[0]:
                        b = follow[0]
                        x = b[0] + sx / 1000.0 * b[2]
                        y = b[1] + sy / 1000.0 * b[3]
                    else:
                        x = sx / 1000.0 * img.size[0]
                        y = sy / 1000.0 * img.size[1]
                used = "slow"
            dist2 = None
            if getattr(args, "two_crop", 0) and follow is not None and follow[0] and brain is not None:
                _b = follow[0]
                _shift = int(args.two_crop)
                _x2, _y2, _ = brain(img, instr, crop_override=(_b[0], _b[1] - _shift, _b[2], _b[3]))
                dist2 = ((x - _x2) ** 2 + (y - _y2) ** 2) ** 0.5
            step_ms = (time.time() - t_step) * 1000
            pyautogui.click(x, y)
            # 注册确认：点击后轮询应用状态，而非固定 sleep 0.45s。
            # 2026-12-10 发现 3/36 个 trial 的点击落在按钮中心却没被记成点击（纯仪器损失）。
            good, waited, retried = False, 0.0, False
            poll = 0.02                      # 轮询粒度：250 ms -> 20 ms（M35），语义不变
            for attempt in range(2):
                for _ in range(int(1.5 / poll)):
                    time.sleep(poll)
                    waited += poll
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
                          "all_buttons": dict(buttons), "dist2": None if dist2 is None else round(dist2, 1),
                          "ok": good, "waited_s": round(waited, 2), "retried": retried,
                          "arm_used": used, "conf_lp": round(lp, 4) if lp is not None else None,
                          "step_ms": round(step_ms)})
            if not good:
                break
            if step == len(seq):
                hit = True
        ok += int(hit)
        n_slow = sum(1 for s in steps if s["arm_used"] == "slow")
        rows.append({"trial": t + 1, "seed": seed, "seq": seq, "hit": hit, "steps": steps,
                     "slow_steps": n_slow, "steps_n": len(steps),
                     "window_origin": list(origin) if origin else None,
                     "crop": list(follow[0]) if follow is not None else (list(crop) if crop else None)})
        print(f"  [{args.policy}:{args.arm} H={args.horizon}] seed {seed}: "
              f"{'PASS' if hit else 'FAIL'} {sum(s['ok'] for s in steps)}/{len(seq)}"
              f" (slow steps {n_slow})", flush=True)
        try:
            proc.terminate()
        except Exception:                                      # noqa: BLE001
            pass
        time.sleep(0.3)

    if slow is not None:
        slow.stop()
    tot_steps = sum(r["steps_n"] for r in rows)
    tot_slow = sum(r["slow_steps"] for r in rows)
    mean_ms = (sum(s["step_ms"] for r in rows for s in r["steps"]) / tot_steps) if tot_steps else 0
    payload = {"arm": args.arm, "horizon": args.horizon, "trials": args.trials,
               "side": args.side, "success": ok, "rate": ok / max(args.trials, 1), "rows": rows,
               "crop": list(crop) if crop else None, "crop_follow": bool(args.crop_follow),
               "labelset": args.labelset, "ckpt": str(args.ckpt),
               "app_grid": args.app_grid, "app_widgets": args.app_widgets,
               "app_skin": args.app_skin,
               "policy": args.policy, "route_threshold": args.route_threshold,
               "fast_preprocess": bool(args.fast_preprocess),
               "cudnn_benchmark": bool(args.cudnn_benchmark), "warmup": int(args.warmup),
               "slow_crop": bool(args.slow_crop), "slow_side": args.side,
               "steps": tot_steps, "slow_steps": tot_slow,
               "slow_rate": round(tot_slow / tot_steps, 3) if tot_steps else None,
               "mean_step_ms": round(mean_ms)}
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if out.exists():
        existing = json.loads(out.read_text(encoding="utf-8")).get("runs", [])
    out.write_text(json.dumps({"runs": existing + [payload]}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"[summary] {args.policy}:{args.arm} H={args.horizon}: {ok}/{args.trials} | "
          f"slow steps {tot_slow}/{tot_steps} | mean {mean_ms:.0f} ms/step")
    return 0


if __name__ == "__main__":
    sys.exit(main())
