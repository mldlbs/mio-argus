"""M226: evaluate Qwen3-VL-8B 4-bit semantic teacher with live env candidate list
on 10 M225 hard paraphrases + 10 M220 exact control instructions.

Prereg: results/paper/M226_PREREG.md (blocking-instrument; 0 training, 0 collection; no clicks).
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
sys.path.insert(0, str(ROOT / "experiments" / "computer_use"))
sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
sys.path.insert(0, str(ROOT / "mio"))
sys.path.insert(0, str(ROOT))

from PIL import Image  # noqa: E402
import pyautogui  # noqa: E402

import m220_paraphrase_policy as M20  # noqa: E402

SERVER = ROOT / "experiments/computer_use/m226_teacher_server.py"
OUT = ROOT / "results/computer_use/m226_8b_semantic_teacher.json"
SHOT = ROOT / "artifacts/computer_use_inloop/m226_teacher_live.png"
SHOT1536 = ROOT / "artifacts/computer_use_inloop/m226_teacher_live_1536.png"
WALL = 30 * 60

HARD = [
    ("Data Source Manager", "Open the window for adding data connections"),
    ("Layout Manager…", "Manage saved map compositions"),
    ("Style Manager…", "Edit how layers are drawn"),
    ("New Print Layout…", "Create a blank page for making a map poster"),
    ("New Spatial Bookmark…", "Save this place on the map for later"),
    ("New GeoPackage Layer…", "Add a layer from a single-file SQLite database"),
    ("New Shapefile Layer…", "Add a layer from an ESRI vector file"),
    ("New SpatiaLite Layer…", "Add a layer from a compact embedded spatial database"),
    ("New Temporary Scratch Layer…", "Add a throwaway drawing surface"),
    ("New Mesh Layer…", "Add a 3D grid dataset"),
]
EXACT = [(lab, f"Click the '{lab}' button") for lab, _ in HARD]


def read_proto(p):
    while True:
        line = p.stdout.readline()
        if not line:
            return None
        if line.startswith("@@"):
            return json.loads(line[2:])


def main():
    t_all = time.time()
    try:
        from client import call
        print("[bridge]", call({"op": "ping"}, timeout=3), flush=True)
        call({"op": "close_dialogs"}, timeout=3)
    except Exception as e:
        print("[warn] bridge", e, flush=True)
    pyautogui.press("esc")
    time.sleep(0.3)
    cands = M20.live_pool()
    print(f"[pool] live candidates={len(cands)}", flush=True)
    # save live screenshot downsized to 1536x864
    im = pyautogui.screenshot().convert("RGB")
    im.save(SHOT)
    im.resize((1536, 864), Image.LANCZOS).save(SHOT1536)
    cand_list = []
    for a in cands:
        text = M20.clean_text(a.get("text") or "")
        cls = a.get("cls") or a.get("control_type") or a.get("kind") or ""
        cand_list.append({"text": text, "cls": cls, "rect": a.get("rect"), "raw_text": a.get("text")})
    print(f"[shot] saved {SHOT1536} size={Image.open(SHOT1536).size}", flush=True)

    env = dict(os.environ, TRANSFORMERS_OFFLINE="1", PYTHONIOENCODING="utf-8")
    p = None
    ready = None
    for attempt in range(1, 3):
        print(f"[teacher] start attempt {attempt}/2", flush=True)
        p = subprocess.Popen(["python", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1,
                             cwd=str(ROOT), env=env)
        try:
            ready = read_proto(p)
        except Exception as e:
            ready = {"error": str(e)}
        print(f"[teacher] ready={ready} load_s={time.time() - t_all:.1f}", flush=True)
        if ready and ready.get("ready"):
            break
        try:
            p.terminate()
        except Exception:
            pass
        p = None
    if not p or not ready or not ready.get("ready"):
        res = {"status": "blocked", "ready": ready, "seconds": round(time.time() - t_all, 1)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[blocked] teacher server failed", flush=True)
        return 2

    trials = []
    timed_out = False
    trials_spec = [("hard", lab, ins) for lab, ins in HARD] + [("exact", lab, ins) for lab, ins in EXACT]
    for i, (arm, label, ins) in enumerate(trials_spec):
        if time.time() - t_all > WALL:
            timed_out = True
            print(f"[stop] wall limit at trial {i}", flush=True)
            break
        p.stdin.write(json.dumps({"image": str(SHOT1536), "instruction": ins,
                                  "candidates": [{"text": c["text"], "cls": c["cls"]} for c in cand_list],
                                  "max_new_tokens": 16}) + "\n")
        p.stdin.flush()
        t0 = time.time()
        d = read_proto(p)
        raw = (d or {}).get("raw", "") if d else ""
        chosen_idx = None
        parse_mode = None
        nums = re.findall(r"\d+", raw)
        if nums:
            for num in nums:
                k = int(num)
                if 1 <= k <= len(cand_list):
                    chosen_idx = k - 1
                    parse_mode = "number"
                    break
        if chosen_idx is None and raw:
            low = raw.lower()
            hits = []
            for j, c in enumerate(cand_list):
                ct = (c["text"] or "").lower().strip()
                if ct and ct in low:
                    hits.append((low.find(ct), j))
            if hits:
                hits.sort()
                chosen_idx = hits[0][1]
                parse_mode = "text_match"
        target_clean = M20.clean_text(label).lower()
        gt_idx = [j for j, c in enumerate(cand_list) if (c["text"] or "").lower().strip() == target_clean]
        if chosen_idx is None:
            correct = False
        else:
            correct = chosen_idx in gt_idx
        chosen_text = cand_list[chosen_idx]["text"] if chosen_idx is not None else None
        rec = {
            "arm": arm, "target": label, "instruction": ins,
            "raw": raw.strip()[:200], "parse_mode": parse_mode,
            "chosen_index": chosen_idx, "chosen_text": chosen_text,
            "gt_indices_count": len(gt_idx), "correct": bool(correct),
            "parse_error": chosen_idx is None,
            "latency_ms": round(float((d or {}).get("ms", (time.time() - t0) * 1000)), 1),
            "error": (d or {}).get("error") if d else "no reply",
        }
        trials.append(rec)
        print(f"[{arm}:{label}] raw={raw.strip()[:50]!r} chosen={chosen_text!r} "
              f"correct={correct} parse={parse_mode} ms={rec['latency_ms']}", flush=True)

    try:
        p.stdin.write(json.dumps({"stop": True}) + "\n")
        p.stdin.flush()
    except Exception:
        pass
    time.sleep(0.5)
    try:
        p.terminate()
    except Exception:
        pass

    def agg(arm):
        rs = [t for t in trials if t["arm"] == arm]
        n = len(rs)
        return {"n": n, "correct": sum(1 for t in rs if t["correct"]),
                "top1": round(sum(1 for t in rs if t["correct"]) / max(n, 1), 4),
                "parse_errors": sum(1 for t in rs if t["parse_error"]),
                "median_latency_ms": (sorted(t["latency_ms"] for t in rs)[len(rs) // 2] if rs else None)}

    hard = agg("hard")
    exact = agg("exact")
    verdict = ("strong" if hard["correct"] >= 7 else ("partial" if hard["correct"] >= 5 else "fail"))
    res = {
        "status": "timeout_partial" if timed_out else ("ok" if len(trials) == len(trials_spec) else "incomplete"),
        "meta": {
            "n_candidates": len(cand_list), "screenshot_1536": str(SHOT1536),
            "prompt": "numbered candidate list (clean text + cls) + 1536x864 screenshot; max_new_tokens=16, do_sample=False",
            "hard_tasks": 10, "exact_tasks": 10,
            "small_ranker_m225_hard_reference": 0.0, "lexical2_m225_hard_reference": 0.1,
            "m220_exact_reference": 10,
            "total_seconds": round(time.time() - t_all, 1),
        },
        "hard": hard, "exact": exact, "verdict": verdict,
        "strong_ge_7": bool(hard["correct"] >= 7),
        "partial_5_6": bool(5 <= hard["correct"] <= 6),
        "fail_lt_5": bool(hard["correct"] < 5),
        "trials": trials,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[hard]", json.dumps(hard, ensure_ascii=False), flush=True)
    print("[exact]", json.dumps(exact, ensure_ascii=False), flush=True)
    print("[verdict]", verdict, f"total={res['meta']['total_seconds']}s", flush=True)
    print(f"[out] {OUT}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
