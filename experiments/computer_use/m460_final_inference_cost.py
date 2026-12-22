"""M460: blocking-instrument local inference latency for the 4 final recommended 127k pixel policies.

Prereg: results/paper/M460_PREREG.md
Measures model forward latency (batch1 median/p95/mean ms; batch8 per-sample ms) on GPU (if available) and CPU
for final recommended checkpoints: Inkscape M451 bs32, Scribus M451 bs64, Blender M447, GIMP M450 s2, using fixed
real 392x248 screenshots from their manifests. Reports ratios vs 8B baselines (19,089 ms M135 slow-arm; 12,500 ms
M5_LATENCY) and vs M416 old checkpoints. Model forward only; 0 train, 0 collect, no network.
"""
import json
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402

from m385_single_vs_dual_head_ablation import PixelPolicyInkscapeXOnly  # noqa: E402

OUT = ROOT / "results/computer_use/m460_final_inference_cost.json"
M416_JSON = ROOT / "results/computer_use/m416_inference_cost.json"
IMG_W, IMG_H = 392, 248
BASELINE_8B_MS = 19089.0      # M135 same-session Qwen3-VL-8B 4-bit slow-arm median
BASELINE_8B_TASK_MS = 12500.0  # M5_LATENCY 12.5 s/task
PARAMS_8B = 8.0e9

POLICIES = [
    {"name": "inkscape_v7_m451_bs32",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/inkscape_v7_dense_wd01_bestlr_bs32_m451.pt",
     "manifest": "artifacts/computer_use/m5v/sprint2_inkscape_fullscreen_v5/manifest.json"},
    {"name": "scribus_v1_m451_bs64",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/scribus_v1_dense_wd01_bestlr_bs64_m451.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_scribus_v1/manifest.json"},
    {"name": "blender_v1_m447",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/blender_v1_dense_wd01_m447.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_blender_v1/manifest.json"},
    {"name": "gimp_v1_m450_s2",
     "ckpt": "artifacts/computer_use/m5v/sprint_m437_ablation/gimp_v1_dense_wd01_bestlr_s2_m450.pt",
     "manifest": "artifacts/computer_use/m5v/sprint3_gimp_v1/manifest.json"},
]


def load_img(path):
    im = Image.open(path).convert("RGB").resize((IMG_W, IMG_H))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return torch.from_numpy(a).permute(2, 0, 1)


def gather_samples(manifest_path, n=8):
    man = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    imgs, tfs, pngs = [], [], []
    for t in man.get("tasks", []):
        valid = bool(t.get("valid") is True or (
            t.get("reset_ok") and t.get("selection", {}).get("selected")
            and (t.get("success") is True or t.get("reached") is True) and t.get("error") is None))
        if not valid:
            continue
        for st in t.get("steps", []):
            if not st.get("png"):
                continue
            imgs.append(load_img(ROOT / st["png"]))
            tfs.append(float(st.get("target_x", t.get("target_x"))))
            pngs.append(st["png"])
            if len(imgs) >= n:
                return torch.stack(imgs), torch.tensor(tfs, dtype=torch.float32), pngs
    return torch.stack(imgs), torch.tensor(tfs, dtype=torch.float32), pngs


def pct(vals, p):
    return float(np.percentile(vals, p))


def measure(model, img1, tf1, x_norm, dev, timed=200, warmup=20):
    model.to(dev)
    model.eval()
    img1 = img1.to(dev)
    tf1 = tf1.to(dev)
    is_cuda = (dev.type == "cuda")

    def sync():
        if is_cuda:
            torch.cuda.synchronize()

    with torch.no_grad():
        for _ in range(warmup):
            model(img1, tf1)
        sync()
        lat = []
        for _ in range(timed):
            sync()
            t0 = time.perf_counter()
            model(img1, tf1)
            sync()
            t1 = time.perf_counter()
            lat.append((t1 - t0) * 1000.0)
    arr = np.array(lat)
    return {"device": str(dev), "n": timed,
            "median_ms": round(float(np.median(arr)), 4),
            "p95_ms": round(pct(arr, 95), 4),
            "mean_ms": round(float(arr.mean()), 4),
            "min_ms": round(float(arr.min()), 4),
            "max_ms": round(float(arr.max()), 4)}


def measure_batch(model, imgs, tfs, x_norm, dev, timed=50, warmup=10):
    model.to(dev)
    model.eval()
    imgs = imgs.to(dev)
    tfs = (tfs / x_norm).reshape(-1, 1).to(dev)
    is_cuda = (dev.type == "cuda")

    def sync():
        if is_cuda:
            torch.cuda.synchronize()

    with torch.no_grad():
        for _ in range(warmup):
            model(imgs, tfs)
        sync()
        t0 = time.perf_counter()
        for _ in range(timed):
            model(imgs, tfs)
        sync()
        t1 = time.perf_counter()
    total_ms = (t1 - t0) * 1000.0
    per_batch = total_ms / timed
    return {"batch_size": int(imgs.shape[0]), "n": timed,
            "median_batch_ms": round(float(per_batch), 4),
            "per_sample_ms": round(float(per_batch / imgs.shape[0]), 4)}


def main():
    t_all = time.time()
    torch_version = torch.__version__
    cuda_avail = torch.cuda.is_available()
    devs = [torch.device("cuda")] if cuda_avail else []
    devs.append(torch.device("cpu"))
    old = json.loads(M416_JSON.read_text(encoding="utf-8")) if M416_JSON.exists() else {}
    results = {"policies": {}, "baselines": {
        "qwen3_vl_8b_slow_arm_median_ms_M135": BASELINE_8B_MS,
        "m5_latency_8b_task_ms": BASELINE_8B_TASK_MS,
        "params_8b": PARAMS_8B,
    }}
    for spec in POLICIES:
        ckpt_path = ROOT / spec["ckpt"]
        man_path = ROOT / spec["manifest"]
        if not ckpt_path.exists() or not man_path.exists():
            raise SystemExit(f"missing policy/manifest: {ckpt_path.exists()} {man_path.exists()}")
        ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        x_norm = float(ck.get("x_norm", 400.0))
        model = PixelPolicyInkscapeXOnly()
        model.load_state_dict(ck["state_dict"])
        n_params = sum(p.numel() for p in model.parameters())
        imgs, tfs, pngs = gather_samples(man_path, 8)
        img1 = imgs[0:1]
        tf1 = (tfs[0:1] / x_norm).reshape(1, 1)
        pol = {"ckpt": spec["ckpt"], "manifest": spec["manifest"], "params": n_params,
               "x_norm": x_norm, "n_batch_imgs": int(imgs.shape[0]), "pngs_head": pngs[:3],
               "batch1": {}, "batch8": {}}
        for dev in devs:
            key = "cuda" if dev.type == "cuda" else "cpu"
            b1 = measure(model, img1, tf1, x_norm, dev)
            b8 = measure_batch(model, imgs, tfs, x_norm, dev)
            pol["batch1"][key] = b1
            pol["batch8"][key] = b8
            print(f"[{spec['name']}][{key}] batch1 median={b1['median_ms']}ms p95={b1['p95_ms']}ms "
                  f"mean={b1['mean_ms']}ms; batch8/sample={b8['per_sample_ms']}ms", flush=True)
        results["policies"][spec["name"]] = pol
    for name, pol in results["policies"].items():
        ratios = {}
        for key in pol["batch1"]:
            med = pol["batch1"][key]["median_ms"]
            ratios[key] = {
                "vs_8b_slow_arm_median_x": round(BASELINE_8B_MS / med, 2) if med > 0 else None,
                "vs_8b_task_12_5s_x": round(BASELINE_8B_TASK_MS / med, 2) if med > 0 else None,
                "inverse_speedup_1_over_x": round(med / BASELINE_8B_MS, 6),
            }
        ratios["param_ratio_127009_vs_8e9"] = round(pol["params"] / PARAMS_8B, 8)
        ratios["param_inverse_8e9_over_127009"] = round(PARAMS_8B / pol["params"], 1)
        pol["ratios"] = ratios
    res = {
        "status": "ok",
        "meta": {"note": "M460 blocking-instrument local model-forward latency for the 4 final recommended 127k pixel "
                         "policies (Inkscape M451 bs32, Scribus M451 bs64, Blender M447, GIMP M450 s2) on fixed "
                         "real 392x248 batches; model forward only (no screenshot/action/verifier/app overhead); "
                         "0 train/0 collect",
                 "seconds": round(time.time() - t_all, 1), "torch": torch_version,
                 "cuda_available": cuda_avail,
                 "cuda_device": torch.cuda.get_device_name(0) if cuda_avail else None,
                 "warmup_batch1": 20, "timed_batch1": 200, "warmup_batch8": 10, "timed_batch8": 50,
                 "m416_ref": {k: (v.get("batch1", {}).get("cuda", {}).get("median_ms"),
                                  v.get("batch1", {}).get("cpu", {}).get("median_ms"))
                              for k, v in old.get("policies", {}).items()}},
        "baselines": results["baselines"],
        "policies": results["policies"],
        "verdict": "measurement-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[verdict]", res["verdict"], "seconds", res["meta"]["seconds"], flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
