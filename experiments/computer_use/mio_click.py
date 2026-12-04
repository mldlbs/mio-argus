"""mio-click：固定布局下的单步点击定位（把已成立的 C1 做成可交付脚本）。

适用（必须满足，否则结果不可信）：
  - 界面布局与训练数据同分布（QGIS / notepad 一类，窗口位置固定）；
  - 目标是**可见文字**的控件，且该文字在训练数据里出现过。
不适用：
  - 新应用、随机布局、图标按钮（名字不可见）→ 会退化成"位置先验"，不要用。

用法：
    python experiments/computer_use/mio_click.py --image shot.png \
        --instruction "Click the '确定' button"
输出：JSON（归一化坐标 + 像素坐标 + 延迟 + 域提示）
"""
import argparse
import json
import sys
import time
from pathlib import Path

import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "mio"), str(ROOT / "experiments" / "computer_use")]

DEFAULT_CKPT = ROOT / "artifacts/checkpoints/inloop_p3_patch768.pth"
DOMAIN_NOTE = ("固定布局单步定位；不做指令语义理解。"
               "新应用/随机布局/图标按钮请勿使用（见 results/paper/E1_FINAL_ASSESSMENT.md）。")


def build(ckpt, res, device):
    from grid_model import PatchModel
    from mio_argus import get_image_processor, get_tokenizer
    m = PatchModel(num_actions=6, freeze_vit=True, freeze_gpt2=True).to(device)
    st = torch.load(str(ckpt), map_location=device)
    m.load_state_dict(st.get("model", st), strict=False)
    m.eval()
    return m, get_tokenizer(), get_image_processor()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--instruction", required=True)
    ap.add_argument("--ckpt", default=str(DEFAULT_CKPT))
    ap.add_argument("--res", type=int, default=768)
    ap.add_argument("--screen", default="", help="屏幕尺寸 WxH（默认取图片尺寸）")
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, tok, proc = build(args.ckpt, args.res, device)

    img = Image.open(args.image).convert("RGB")
    W, H = img.size
    if args.screen:
        W, H = (int(v) for v in args.screen.lower().split("x"))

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
        "point_norm": [round(float(coord[0]), 4), round(float(coord[1]), 4)],
        "point_px": [round(float(coord[0]) * W, 1), round(float(coord[1]) * H, 1)],
        "action_id": action,
        "latency_ms": round(ms, 1),
        "ckpt": Path(args.ckpt).name,
        "res": args.res,
        "domain_note": DOMAIN_NOTE,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
