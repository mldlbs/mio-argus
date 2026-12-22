"""M487: read-only feasibility check for local Qwen3-VL-8B same-task baseline on M5-V screenshots.

Prereg: results/paper/M487_PREREG.md. No model loading/inference, 0 train, 0 collect.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m487_vlm_baseline_feasibility.json"
MODEL_ID = "Qwen/Qwen3-VL-8B-Instruct"


def pkg_version(name):
    try:
        import importlib.metadata as md
        return md.version(name)
    except Exception:
        return None


def main():
    t_all = time.time()
    issues = []
    # 1. HF cache dirs
    cache_candidates = []
    home = Path.home()
    for base in (home / ".cache" / "huggingface" / "hub",
                 home / ".cache" / "huggingface" / "transformers",
                 Path(r"D:\hf_cache"), Path(r"C:\hf_cache"), Path(r"D:\models")):
        if base.exists():
            cache_candidates.append(str(base))
    model_dirs = []
    for base in [Path(p) for p in cache_candidates]:
        try:
            for p in base.iterdir():
                nm = p.name.lower()
                if "qwen" in nm and ("vl" in nm or "3" in nm):
                    sz = 0
                    try:
                        for f in p.rglob("*"):
                            if f.is_file():
                                sz += f.stat().st_size
                    except Exception:
                        pass
                    model_dirs.append({"path": str(p), "name": p.name, "size_gb": round(sz / 1e9, 2)})
        except Exception:
            pass
    # 2. GPU / CUDA device query (no model)
    gpu = {}
    try:
        import torch
        gpu["torch"] = torch.__version__
        gpu["cuda_available"] = torch.cuda.is_available()
        if torch.cuda.is_available():
            gpu["device_name"] = torch.cuda.get_device_name(0)
            props = torch.cuda.get_device_properties(0)
            gpu["total_memory_gb"] = round(props.total_memory / 1e9, 2)
            free, total = torch.cuda.mem_get_info(0)
            gpu["free_memory_gb"] = round(free / 1e9, 2)
            gpu["mem_total_gb"] = round(total / 1e9, 2)
    except Exception as e:
        gpu["error"] = repr(e)
    nvidia = {}
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free",
                            "--format=csv,noheader"], capture_output=True, text=True, timeout=15)
        nvidia = {"returncode": r.returncode, "stdout": (r.stdout or "").strip().splitlines()[:4]}
    except Exception as e:
        nvidia = {"error": repr(e)}
    # 3. packages in audit_env
    pkgs = {k: pkg_version(k) for k in ("torch", "transformers", "bitsandbytes", "accelerate", "vllm", "Pillow")}
    # 4. scripts exist
    scripts = {}
    for rel in ("experiments/computer_use/m226_teacher_server.py",
                "experiments/computer_use/m223_fanout_v2_8b.py",
                "experiments/computer_use/m226_8b_semantic_teacher.py"):
        scripts[rel] = (ROOT / rel).exists()
    # 5. disk free on C/D
    disk = {}
    for drv in ("C:\\", "D:\\"):
        try:
            u = shutil.disk_usage(drv)
            disk[drv] = {"free_gb": round(u.free / 1e9, 2), "total_gb": round(u.total / 1e9, 2)}
        except Exception:
            pass
    # feasibility heuristic
    weights_ok = any("qwen" in d["name"].lower() for d in model_dirs) or bool(pkgs.get("transformers"))
    feasible = bool(gpu.get("cuda_available") and gpu.get("free_memory_gb", 0) >= 5.0 and pkgs.get("transformers"))
    if not feasible:
        issues.append("cuda_or_transformers_or_vram_insufficient")
    res = {"status": "ok",
           "meta": {"note": "M487 read-only feasibility check for local Qwen3-VL-8B same-task baseline on M5-V "
                            "screenshots; no model loaded/inference; 0 train/0 collect",
                    "seconds": round(time.time() - t_all, 1)},
           "model_id": MODEL_ID,
           "hf_cache_bases": cache_candidates,
           "model_dirs_found": model_dirs,
           "gpu": gpu, "nvidia_smi": nvidia, "packages": pkgs, "scripts": scripts, "disk": disk,
           "issues": issues,
           "feasible_now": feasible,
           "next_plan": "Use existing m226_teacher_server.py (Qwen3-VL-8B-Instruct 4-bit via transformers/bitsandbytes, TRANSFORMERS_OFFLINE=1) or a small script loading the same model to score M5-V task screenshots: for each category use fixed holdout/live PNGs (e.g., 2-4 task screenshots per category from M5-V manifests) with prompt 'red/magenta object x appears at ...; target is ...; output predicted x' -> parse numeric; report MAE/dose exact vs 127k policy. Run only if feasible_now true and budget/time allows.",
           "verdict": "487-feasibility-ok" if not issues or feasible else "487-feasibility-partial"}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[feasibility]", json.dumps({"gpu": gpu, "nvidia": nvidia, "model_dirs": model_dirs,
                                       "packages": pkgs, "feasible_now": feasible, "issues": issues,
                                       "verdict": res["verdict"]}, ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)


if __name__ == "__main__":
    main()
