"""M223: valid same-set Qwen3-VL-8B 4-bit zero-shot baseline on fanout_v2 (1536x864).

Prereg: results/paper/M223_PREREG.md (blocking-instrument; 0 training, 0 collection).
Uses screenshot_1536 and rect_1536 from fanout_v2/20261217_004010/demo.json (175 rows).
"""
import collections
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
V2_DIR = ROOT / "artifacts/computer_use_inloop/fanout_v2/20261217_004010"
V2_DEMO = V2_DIR / "demo.json"
SERVER = ROOT / "experiments/computer_use/slow_arm_server.py"
OUT = ROOT / "results/computer_use/m223_fanout_v2_8b.json"
PARTIAL = ROOT / "artifacts/computer_use_inloop/m223_8b_partial.json"
M218 = ROOT / "results/computer_use/m218_fanout_ranker.json"
WALL_LIMIT_S = 30 * 60
PAT = re.compile(r"^Click the '(.+)' (menuitem|menu|button|checkbox|edit)$")


def read_proto(proc):
    while True:
        line = proc.stdout.readline()
        if not line:
            return None
        if line.startswith("@@"):
            return json.loads(line[2:])


def main():
    t_all = time.time()
    raw = json.load(open(V2_DEMO, encoding="utf-8"))
    rows = []
    for r in raw:
        m = PAT.match(r["instruction"])
        role = m.group(2) if m else "other"
        L, T, R, B = [float(v) for v in r["rect_1536"]]
        rows.append({"id": r["id"], "path": r["screenshot_1536"],
                     "path_2560": r["screenshot"], "instruction": r["instruction"],
                     "role": role, "rect": [L, T, R, B], "screen": [1536, 864]})
    print(f"[data] rows={len(rows)} images={len({r['path'] for r in rows})}", flush=True)

    env = dict(os.environ, TRANSFORMERS_OFFLINE="1", PYTHONIOENCODING="utf-8")
    p8 = None
    ready = None
    for attempt in range(1, 3):
        print(f"[8b] start attempt {attempt}/2", flush=True)
        p8 = subprocess.Popen(["python", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1,
                              cwd=str(ROOT), env=env)
        try:
            ready = read_proto(p8)
        except Exception as e:
            ready = {"error": str(e)}
        print(f"[8b] ready={ready} load_s={time.time() - t_all:.1f}", flush=True)
        if ready and ready.get("ready"):
            break
        try:
            p8.terminate()
        except Exception:
            pass
        p8 = None
    if not p8 or not ready or not ready.get("ready"):
        res = {"status": "blocked", "ready": ready, "seconds": round(time.time() - t_all, 1)}
        OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("[blocked] 8B server failed to start", flush=True)
        return 2

    from PIL import Image
    per_row = []
    timed_out = False
    for i, r in enumerate(rows):
        if time.time() - t_all > WALL_LIMIT_S:
            print(f"[stop] wall limit 30min at row {i}; not shrinking set, recording timeout", flush=True)
            timed_out = True
            break
        img = Image.open(r["path"])
        W, H = img.size
        L, T, R, B = r["rect"]
        p8.stdin.write(json.dumps({"image": r["path"], "instruction": r["instruction"], "side": 0}) + "\n")
        p8.stdin.flush()
        t0 = time.time()
        d = read_proto(p8)
        if not d or "error" in d or "x" not in d:
            b = {"px": None, "py": None, "hit": False, "err_px": None,
                 "error": (d or {}).get("error", "no reply"),
                 "raw": (d or {}).get("raw"), "latency_ms": round((time.time() - t0) * 1000, 1)}
        else:
            px = float(d["x"]) / 1000.0 * W
            py = float(d["y"]) / 1000.0 * H
            hit = bool(L <= px <= R and T <= py <= B)
            cx, cy = (L + R) / 2.0, (T + B) / 2.0
            b = {"px": round(px, 1), "py": round(py, 1), "hit": hit,
                 "err_px": round(math.hypot(px - cx, py - cy), 1),
                 "latency_ms": round(float(d.get("ms", (time.time() - t0) * 1000)), 1)}
        per_row.append({"id": r["id"], "instruction": r["instruction"], "role": r["role"],
                        "image_size": [W, H], "target_rect_1536": [round(v, 2) for v in r["rect"]],
                        "8b": b})
        if (i + 1) % 10 == 0:
            hits = sum(1 for x in per_row if x["8b"]["hit"])
            print(f"[{i + 1}/{len(rows)}] hits={hits} elapsed={(time.time() - t_all) / 60:.1f}min", flush=True)
            PARTIAL.write_text(json.dumps({"done": len(per_row), "rows": per_row}, ensure_ascii=False), encoding="utf-8")
    try:
        p8.stdin.write(json.dumps({"stop": True}) + "\n")
        p8.stdin.flush()
    except Exception:
        pass
    time.sleep(0.5)
    try:
        p8.terminate()
    except Exception:
        pass

    n = len(per_row)
    hits = sum(1 for r in per_row if r["8b"]["hit"])
    parse_errors = sum(1 for r in per_row if r["8b"]["px"] is None)
    errs = sorted(r["8b"]["err_px"] for r in per_row if r["8b"].get("err_px") is not None)
    lats = sorted(r["8b"]["latency_ms"] for r in per_row)
    by_role = {}
    for role in sorted({r["role"] for r in per_row}):
        rs = [r for r in per_row if r["role"] == role]
        by_role[role] = {"n": len(rs), "hits": sum(1 for r in rs if r["8b"]["hit"]),
                         "hit_rate": round(sum(1 for r in rs if r["8b"]["hit"]) / len(rs), 4)}
    overall = {
        "n": n, "expected_n": len(rows), "hits": hits,
        "hit_rate": round(hits / max(n, 1), 4),
        "parse_errors": parse_errors,
        "median_err_px": round(errs[len(errs) // 2], 1) if errs else None,
        "median_latency_ms": round(lats[len(lats) // 2], 1) if lats else None,
        "total_seconds": round(time.time() - t_all, 1),
    }
    env_rate = 171 / 175
    # env per-row comparison if full set
    env_map = {}
    if M218.exists():
        try:
            em = json.load(open(M218, encoding="utf-8"))
            for pr in em.get("per_row", []):
                env_map[pr["id"]] = bool(pr["model"]["top1"])
        except Exception:
            env_map = {}
    comp = None
    if n == len(rows):
        c = collections.Counter()
        for r in per_row:
            s = env_map.get(r["id"])
            b = bool(r["8b"]["hit"])
            if s is True and b:
                c["both"] += 1
            elif s is True and not b:
                c["env_only"] += 1
            elif s is False and b:
                c["8b_only"] += 1
            elif s is False and not b:
                c["neither"] += 1
        comp = dict(c)
    res = {
        "status": "timeout_partial" if timed_out else ("ok" if n == len(rows) else "incomplete"),
        "meta": {
            "v2_demo": str(V2_DEMO), "rows": len(rows), "unique_images": len({r["path"] for r in rows}),
            "image_size": [1536, 864],
            "model": "Qwen3-VL-8B-Instruct-4bit (slow_arm_server.py, side=0)",
            "criterion": "hit if predicted (x/1000*1536, y/1000*864) inside rect_1536",
            "wall_limit_s": WALL_LIMIT_S, "timed_out": timed_out,
            "env_ranker_reference": {"m218_top1": 171, "n": 175, "rate": round(env_rate, 4)},
            "note": "fanout_v2 preserves exact M217 175-row set; 1536x864 valid images; M221 invalid run not used",
        },
        "overall": overall, "by_role": by_role,
        "comparison": {
            "env_ranker_hits": 171, "env_ranker_rate": round(env_rate, 4),
            "eight_b_hits": hits, "eight_b_rate": round(hits / max(n, 1), 4),
            "env_minus_8b": round(env_rate - hits / max(n, 1), 4),
            "env_beats_8b": (bool(hits / n < env_rate) if n == len(rows) else None),
            "per_row_agreement": comp,
        },
        "per_row": per_row,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[overall]", json.dumps(overall, ensure_ascii=False), flush=True)
    print("[by_role]", json.dumps(by_role, ensure_ascii=False), flush=True)
    print("[comparison]", json.dumps(res["comparison"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)
    return 0 if (not timed_out and n == len(rows)) else 3


if __name__ == "__main__":
    sys.exit(main())
