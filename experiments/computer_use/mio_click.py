"""mio-click：单步点击定位（把已成立的结论做成可交付脚本）。

两个臂：

  --arm patch    （默认）本项目 ViT+GPT-2+LoRA（`inloop_p3_patch768.pth`）
                 ⇒ 适合**固定布局**（QGIS/notepad 一类）；换布局会退化成位置先验。
  --arm florence 微调后的 Florence-2-base 232M（`florence_tk/final.pth`）
                 ⇒ 在**受控界面**（文字清晰、布局随机）上 12/12、2px；
                 需要在 `artifacts/audit_env` 里跑（transformers 4.51.3）。

不适用（两个臂都一样）：真实 GUI 的小控件（约 20px 高）——见
`results/computer_use/M4C_RESOLUTION_CEILING.md`（768 输入是架构固定）。

用法：
    python experiments/computer_use/mio_click.py --image shot.png \
        --instruction "Click the '确定' button"
    artifacts\\audit_env\\Scripts\\python.exe experiments/computer_use/mio_click.py \
        --arm florence --image shot.png --instruction "Click the 'Alpha' button"
输出：JSON（归一化坐标 + 像素坐标 + 延迟 + 域提示）
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "mio"), str(ROOT / "experiments" / "computer_use")]

DEFAULT_CKPT = ROOT / "artifacts/checkpoints/inloop_p3_patch768.pth"
FLORENCE_CKPT = ROOT / "artifacts/computer_use_inloop/florence_tk/final.pth"
FLORENCE_MODEL = "microsoft/Florence-2-base"
ROUTE_THRESHOLD = -0.50      # E6: Tk lp >= -0.391, real GUI <= -0.601 (balanced margins)
DOMAIN_NOTE = ("单步定位，不做指令语义理解。"
               "真实 GUI 的小控件不可用；换应用/图标按钮请勿使用"
               "（见 results/computer_use/M4C_RESOLUTION_CEILING.md）。")


def build(ckpt, res, device):
    from grid_model import PatchModel
    from mio_argus import get_image_processor, get_tokenizer
    m = PatchModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    st = torch.load(str(ckpt), map_location=device)
    m.load_state_dict(st.get("model", st), strict=False)
    m.eval()
    return m, get_tokenizer(), get_image_processor()


def build_florence(ckpt, device):
    from transformers import AutoModelForCausalLM, AutoProcessor
    m = AutoModelForCausalLM.from_pretrained(FLORENCE_MODEL, trust_remote_code=True,
                                             torch_dtype=torch.float32)
    m.load_state_dict(torch.load(str(ckpt), map_location="cpu"), strict=False)
    m.to(device).eval()
    return m, AutoProcessor.from_pretrained(FLORENCE_MODEL, trust_remote_code=True)


def first_box(txt):
    locs = [int(v) for v in re.findall(r"<loc_(\d+)>", txt or "")]
    return locs[:4] if len(locs) >= 4 else None


def emit(result, out):
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text, encoding="utf-8")
        print(f"[out] {out}")
    else:
        print(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", default="", help="截图路径（--advise-horizon 时可省略）")
    ap.add_argument("--instruction", default="", help="指令（--advise-horizon 时可省略）")
    ap.add_argument("--ckpt", default=str(DEFAULT_CKPT))
    ap.add_argument("--res", type=int, default=768)
    ap.add_argument("--screen", default="", help="屏幕尺寸 WxH（默认取图片尺寸）")
    ap.add_argument("--arm", default="patch", choices=["patch", "florence"])
    ap.add_argument("--out", default="", help="把 JSON 写到该文件（避免控制台编码问题）")
    ap.add_argument("--route", action="store_true",
                    help="用生成对数概率判断域：lp >= 阈值 采纳，否则提示回退慢臂")
    ap.add_argument("--threshold", type=float, default=ROUTE_THRESHOLD,
                    help="路由阈值（默认 −0.50，跨域标定；在 Tk 这类单域任务上建议 −0.60，"
                         "见 HYBRID_GUIDE §1.1 与 M4HY_RESULTS §3.1）")
    ap.add_argument("--advise-horizon", type=int, default=0,
                    help="只给建议、不推理：按已验证的规则打印该用哪个臂（H<=2 快臂，H>=3 慢臂）")
    args = ap.parse_args()
    if not args.image or not args.instruction:
        if not args.advise_horizon:
            ap.error("--image and --instruction are required")

    if args.advise_horizon:
        h = args.advise_horizon
        arm = "fast (10^8, 0.4 s/step)" if h <= 2 else "slow (Qwen3-VL-8B, ~12.5 s/step)"
        print(f"[advise] H={h} -> {arm}")
        print("[advise] 依据：M4HY_RESULTS / M5C_RESULTS；单域内不要按置信度路由，见 HYBRID_GUIDE §1.1")
        return 0

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    img = Image.open(args.image).convert("RGB")
    W, H = img.size
    if args.screen:
        W, H = (int(v) for v in args.screen.lower().split("x"))

    if args.arm == "florence":
        ck = Path(args.ckpt) if args.ckpt != str(DEFAULT_CKPT) else FLORENCE_CKPT
        model, proc = build_florence(ck, device)
        phrase = re.search(r"'([^']+)'", args.instruction)
        text = "<CAPTION_TO_PHRASE_GROUNDING>" + (phrase.group(1) if phrase else
                                                  args.instruction) + " button"
        t0 = time.time()
        inputs = proc(text=text, images=img, return_tensors="pt").to(device)
        with torch.no_grad():
            out = model.generate(input_ids=inputs["input_ids"],
                                 pixel_values=inputs["pixel_values"],
                                 max_new_tokens=24,
                                 num_beams=1 if args.route else 3,
                                 do_sample=False,
                                 output_scores=bool(args.route),
                                 return_dict_in_generate=bool(args.route))
        if args.route:
            txt = proc.batch_decode(out.sequences, skip_special_tokens=False)[0]
            scores = torch.stack(out.scores).float()
            ids = out.sequences[0, -len(out.scores):]
            logp = torch.log_softmax(scores[:, 0, :], dim=-1)
            lp = float(logp[torch.arange(len(ids)), ids].mean())
            accepted = lp >= args.threshold
        else:
            txt = proc.batch_decode(out, skip_special_tokens=False)[0]
            lp, accepted = None, None
        b = first_box(txt)
        ms = (time.time() - t0) * 1000
        if b is None:
            emit({"error": "no box", "domain_note": DOMAIN_NOTE,
                  "confidence_lp": lp, "accepted": accepted}, args.out)
            return 2
        x = (b[0] + b[2]) / 2 / 1000
        y = (b[1] + b[3]) / 2 / 1000
        result = {
            "arm": "florence-232M",
            "point_norm": [round(x, 4), round(y, 4)],
            "point_px": [round(x * W, 1), round(y * H, 1)],
            "latency_ms": round(ms, 1),
            "ckpt": ck.name,
            "domain_note": DOMAIN_NOTE,
        }
        if args.route:
            result.update({
                "confidence_lp": round(lp, 4),
                "route_threshold": args.threshold,
                "accepted": bool(accepted),
                "fallback": None if accepted else "UGround-V1-2B (21 s, real GUI 40%)",
            })
        emit(result, args.out)
        return 0

    model, tok, proc = build(args.ckpt, args.res, device)

    t0 = time.time()
    px = proc(images=img.resize((args.res, args.res)), return_tensors="pt",
              do_resize=False)["pixel_values"].to(device)
    enc = tok(args.instruction, return_tensors="pt", truncation=True, max_length=64,
              padding="max_length")
    with torch.no_grad():
        out = model(px, enc["input_ids"].to(device), enc["attention_mask"].to(device))
    coord = out["coord_pred"][0].float().cpu().numpy()
    action = int(out["action_logits"].argmax(-1).item())
    ms = (time.time() - t0) * 1000

    result = {
        "arm": "patch-220M",
        "point_norm": [round(float(coord[0]), 4), round(float(coord[1]), 4)],
        "point_px": [round(float(coord[0]) * W, 1), round(float(coord[1]) * H, 1)],
        "action_id": action,
        "latency_ms": round(ms, 1),
        "ckpt": Path(args.ckpt).name,
        "res": args.res,
        "domain_note": DOMAIN_NOTE,
    }
    emit(result, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
