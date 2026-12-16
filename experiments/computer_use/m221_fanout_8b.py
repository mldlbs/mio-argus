"""M221: same-set Qwen3-VL-8B-Instruct 4-bit zero-shot baseline on M217 fanout 175 rows.

Prereg: results/paper/M221_PREREG.md (blocking-instrument; 0 training, 0 collection).
Uses cached Qwen3-VL-8B-Instruct via slow_arm_server.py stdin/stdout protocol.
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
FANOUT = ROOT / "artifacts/computer_use_inloop/fanout/20261216_214101/demo.json"
SERVER = ROOT / "experiments/computer_use/slow_arm_server.py"
OUT = ROOT / "results/computer_use/m221_fanout_8b.json"
PARTIAL = ROOT / "artifacts/computer_use_inloop/m221_8b_partial.json"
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
    raw = json.load(open(FANOUT, encoding="utf-8"))
    rows = []
    for r in raw:
        m = PAT.match(r["instruction"])
        role = m.group(2) if m else "other"
        L, T, R, B = [float(v) for v in r["meta"]["rect"]]
        rows.append({"id": r["id"], "path": str(ROOT / r["screenshot"]) if not Path(r["screenshot"]).is_absolute() else r["screenshot"],
                     "instruction": r["instruction"], "role": role,
                     "rect_screen": [L, T, R, B], "screen": r.get("screen", [2560, 1440])})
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
            print(f"[stop] wall limit 30min at row {i}; NOT shrinking set, recording timeout", flush=True)
            timed_out = True
            break
        img = Image.open(r["path"])
        W, H = img.size
        sw, sh = r["screen"][:2]
        # target rect in image coords if screenshot scaled relative to screen coords
        L, T, R, B = r["rect_screen"]
        ix, iy = W / sw, H / sh
        rect_img = [L * ix, T * iy, R * ix, B * iy]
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
            hit = bool(rect_img[0] <= px <= rect_img[2] and rect_img[1] <= py <= rect_img[3])
            cx, cy = (rect_img[0] + rect_img[2]) / 2.0, (rect_img[1] + rect_img[3]) / 2.0
            b = {"px": round(px, 1), "py": round(py, 1), "hit": hit,
                 "err_px": round(math.hypot(px - cx, py - cy), 1),
                 "latency_ms": round(float(d.get("ms", (time.time() - t0) * 1000)), 1)}
        row_out = {"id": r["id"], "instruction": r["instruction"], "role": r["role"],
                   "image_size": [W, H], "target_rect_img": [round(v, 1) for v in rect_img],
                   "8b": b}
        per_row.append(row_out)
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
    env_hit_rate = 171 / 175
    res = {
        "status": "timeout_partial" if timed_out else ("ok" if n == len(rows) else "incomplete"),
        "meta": {
            "fanout": str(FANOUT), "rows": len(rows), "unique_images": len({r["path"] for r in rows}),
            "model": "Qwen3-VL-8B-Instruct-4bit (slow_arm_server.py)",
            "criterion": "hit if predicted (px,py) inside meta.rect (target_rect_img); x,y from 0-1000",
            "wall_limit_s": WALL_LIMIT_S, "timed_out": timed_out,
            "env_ranker_reference": {"m218_top1": 171, "n": 175, "rate": round(env_hit_rate, 4)},
        },
        "overall": overall,
        "by_role": by_role,
        "comparison": {
            "env_ranker_hits": 171, "env_ranker_rate": round(env_hit_rate, 4),
            "eight_b_hits": hits, "eight_b_rate": round(hits / max(n, 1), 4),
            "env_minus_8b": round(env_hit_rate - hits / max(n, 1), 4),
            "env_beats_8b": bool(hits / max(n, 1) < env_hit_rate) if n == len(rows) else None,
        },
        "per_row": per_row,
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[overall]", json.dumps(overall, ensure_ascii=False), flush=True)
    print("[by_role]", json.dumps(by_role, ensure_ascii=False), flush=True)
    print("[comparison]", json.dumps(res["comparison"], ensure_ascii=False), flush=True)
    print(f"[out] {OUT}", flush=True)
    return 0 if not timed_out and n == len(rows) else 3


if __name__ == "__main__":
    sys.exit(main())
