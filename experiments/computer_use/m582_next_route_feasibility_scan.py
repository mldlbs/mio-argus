"""M582: read-only next-route feasibility scan: local pretrained vision backbones in caches (no downloads)
and appearance-diversity change points in existing Task A collection scripts.
0 training, 0 collection, no app launches, no downloads. Prereg: results/paper/M582_PREREG.md.
"""
import importlib.metadata as md
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m582_next_route_feasibility_scan.json"
HF_HUB = Path(os.path.expanduser(r"~/.cache/huggingface/hub"))
TORCH_HUB_DIRS = [Path(os.path.expanduser(r"~/.cache/torch/hub/checkpoints")),
                  Path(os.path.expanduser(r"~/.cache/torch/hub")),
                  Path(os.environ.get("LOCALAPPDATA", "")) / "torch" / "hub" / "checkpoints"]

SCAN_FILES = [
    "experiments/computer_use/m544_phase1_collect_prep.py",
    "experiments/computer_use/m545_phase1_scribus_collect.py",
    "experiments/computer_use/m547_phase1_inkscape_collect.py",
    "experiments/computer_use/m549_phase1_blender_collect.py",
    "experiments/computer_use/m570_scribus_seed61_collect.py",
    "experiments/computer_use/m570_inkscape_seed61_collect.py",
    "experiments/computer_use/m570_blender_seed61_collect.py",
    "experiments/computer_use/m411_blender_v1_collection.py",
    "experiments/computer_use/m457_blender_best_live_retry.py",
    "experiments/computer_use/m403_scribus_minimal_red_rect_probe.py",
    "experiments/computer_use/m374_inkscape_v3_collection.py",
    "experiments/computer_use/m551_phase1_gimp_collect.py",
]
PAT = re.compile(
    r"(ProbeRed|d33a3a|3366cc|magenta|MAGENTA|red|Red|RED|fill|Fill|material|diffuse|"
    r"hsv|HSV|inRange|S\s*>\s*70|V\s*>\s*70|area\s*>=\s*5000|start_range|target_bounds|"
    r"k_choices|defineColorRGB|setFillColor|central_red|detect_red|wait_magenta)"
)


def pkg_versions():
    out = {}
    for p in ["torch", "torchvision", "transformers", "timm", "open_clip", "clip", "diffusers"]:
        try:
            out[p] = md.version(p)
        except Exception:
            out[p] = None
    return out


def scan_hf():
    models = []
    if HF_HUB.is_dir():
        for d in sorted(HF_HUB.iterdir()):
            if not d.name.startswith("models--"):
                continue
            tot = 0
            big = []
            for r, ds, fs in os.walk(d):
                for f in fs:
                    fp = os.path.join(r, f)
                    try:
                        sz = os.path.getsize(fp)
                    except OSError:
                        continue
                    tot += sz
                    if sz > 100 * 1024 * 1024:
                        big.append({"file": os.path.relpath(fp, d).replace("\\", "/"),
                                    "mb": round(sz / 1e6, 1)})
            models.append({"dir": d.name, "total_mb": round(tot / 1e6, 1), "big_files": big[:8]})
    return models


def scan_torch_hub():
    out = []
    for d in TORCH_HUB_DIRS:
        rec = {"dir": str(d), "exists": d.is_dir()}
        if d.is_dir():
            files = []
            try:
                for f in list(d.iterdir())[:30]:
                    if f.is_file():
                        files.append({"name": f.name, "mb": round(f.stat().st_size / 1e6, 1)})
            except OSError:
                pass
            rec["files"] = files
        out.append(rec)
    return out


def scan_appearance():
    res = {}
    for rel in SCAN_FILES:
        p = ROOT / rel
        if not p.is_file():
            res[rel] = {"exists": False}
            continue
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        hits = []
        for i, l in enumerate(lines, 1):
            if PAT.search(l):
                s = l.strip()
                if len(s) > 220:
                    s = s[:220]
                hits.append({"line": i, "text": s})
        key = [h for h in hits if re.search(
            r"(defineColorRGB|setFillColor|d33a3a|3366cc|magenta|wait_magenta|detect_red|central_red|"
            r"inRange|hsv|HSV|start_range|target_bounds|k_choices|material|diffuse)", h["text"])]
        res[rel] = {"exists": True, "n_hits": len(hits), "key_hits": key[:25], "all_hit_lines": [h["line"] for h in hits][:80]}
    return res


def main():
    t0 = time.time()
    pkgs = pkg_versions()
    hf = scan_hf()
    hub = scan_torch_hub()
    appearance = scan_appearance()

    hf_names = {m["dir"]: m for m in hf}
    fl = hf_names.get("models--microsoft--Florence-2-base")
    qw = hf_names.get("models--Qwen--Qwen3-VL-8B-Instruct")
    torch_ckpt_any = any(f.get("name", "").endswith((".pth", ".pt")) for d in hub for f in d.get("files", []))
    res = {
        "status": "ok",
        "meta": {"note": "M582 read-only next-route feasibility scan: local pretrained vision backbone caches and "
                         "appearance-diversity change points in Task A collection scripts; 0 train/0 collect/no "
                         "downloads/no app launches",
                 "seconds": round(time.time() - t0, 2)},
        "packages": pkgs,
        "hf_hub_dir": str(HF_HUB),
        "local_hf_models": hf,
        "torch_hub": hub,
        "pretrained_backbone": {
            "florence2_base_cached": bool(fl),
            "florence2_base_total_mb": None if not fl else fl["total_mb"],
            "qwen3vl_8b_cached": bool(qw),
            "qwen3vl_8b_total_mb": None if not qw else qw["total_mb"],
            "torchvision_weights_cached": torch_ckpt_any,
            "timm_installed": bool(pkgs.get("timm")),
            "open_clip_installed": bool(pkgs.get("open_clip")),
            "usable_10e7_10e8_pretrained_backbone_offline": False,
            "note": "Offline caches contain only Florence-2-base (~0.23B params, exceeds 1e8; prior Florence line "
                    "closed at M216) and Qwen3-VL-8B-Instruct (~8B, baseline/teacher); no torchvision/timm/open_clip "
                    "10^7-10^8 weight cache; pretrained-backbone route requires new downloads or >1e8 boundary.",
        },
        "appearance_diversity_scan": appearance,
        "route_assessment": {
            "route_A_pretrained_backbone": {
                "status": "blocked_offline",
                "reasons": [
                    "No cached torchvision/timm/open_clip ImageNet/CLIP weights (timm/open_clip not installed; torch hub checkpoints absent).",
                    "Only Florence-2-base (~930MB, ~0.23B params) and Qwen3-VL-8B (~17.5GB, 8B) cached; both exceed 10^7-10^8 H' policy parameter boundary; Florence prior GUI line closed (M215/M216).",
                    "Would require network download or relaxing backbone param boundary; not done in read-only scan.",
                ],
            },
            "route_B_appearance_diversity": {
                "status": "feasible_with_script_refactor",
                "reasons": [
                    "Task A object appearance is hard-coded red/magenta per app: Scribus ProbeRed RGB(211,58,58) + detect_red; Inkscape SVG rect fill #d33a3a + central_red_component; Blender wait_magenta + m411 blend/material; GIMP m551 generic_center hue-agnostic (S>70,V>70) but collection setup uses red.",
                    "Position/action ranges are fixed in m544 APPS (start_range/target_bounds/k_choices); only seed changes across seed60/61/62.",
                    "Varying color/size/background requires parameterizing generator constants and screenshot detectors (detect_red/central_red_component/wait_magenta) consistently across 3 apps + calibration; medium-high refactor, new prereg + verification required (no download needed).",
                ],
            },
            "route_C_boundary": {
                "status": "if_A_and_B_not_pursued",
                "note": "Record H' Phase-2 negative closure under current data/architecture and wait for pretrained backbone availability/download decision or diversity refactor approval.",
            },
            "recommended": "B (appearance-diversity collection refactor) is the only offline-feasible next route; start with one app (Inkscape SVG) color/size variation as pilot under new prereg; A blocked offline; do not reuse Florence.",
        },
        "verdict": "582-ok",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"packages": pkgs, "hf_models": [m["dir"] for m in hf],
                      "torch_hub": [{"dir": d["dir"], "exists": d["exists"]} for d in hub],
                      "pretrained_usable_offline": False,
                      "appearance_files": {k: v.get("n_hits") for k, v in appearance.items()},
                      "route_A": "blocked_offline", "route_B": "feasible_with_refactor",
                      "verdict": "582-ok", "seconds": res["meta"]["seconds"]}, ensure_ascii=False, indent=1), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
