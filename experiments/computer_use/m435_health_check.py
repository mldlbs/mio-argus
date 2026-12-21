"""M432: read-only M5-V health check (QGIS canonical, no leftover app processes, git status). 0 train/0 collect."""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
OUT = ROOT / "results/computer_use/m435_health_check.json"
CANON_EXT = [115.12303460969052, 39.40101687960277, 117.80195459767994, 41.09967699481202]
CANON_SCALE = 318059.1985124024


def main():
    t0 = time.time()
    sys.path.insert(0, str(ROOT / "experiments" / "qgis" / "qgis_bridge"))
    from client import call
    ping = call({"op": "ping"}, timeout=5)
    canvas = call({"op": "canvas"}, timeout=5)
    ext = canvas.get("extent") if isinstance(canvas, dict) else None
    scale = canvas.get("scale") if isinstance(canvas, dict) else None
    canonical = bool(isinstance(canvas, dict) and canvas.get("ok")
                     and abs(float(scale or 0) - CANON_SCALE) < 0.01
                     and isinstance(ext, list) and len(ext) == 4
                     and all(abs(float(a) - float(b)) < 1e-4 for a, b in zip(ext, CANON_EXT)))
    import psutil
    names = ("inkscape", "scribus", "blender", "gimp", "pcbnew", "freecad", "kicad")
    leftovers = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            nm = (p.info.get("name") or "").lower()
            if any(k in nm for k in names):
                leftovers.append({"pid": p.info["pid"], "name": p.info.get("name")})
        except Exception:
            pass
    st = subprocess.run(["git", "status", "--short"], capture_output=True, text=True, cwd=str(ROOT))
    unpushed = subprocess.run(["git", "rev-list", "--count", "origin/master..HEAD"],
                              capture_output=True, text=True, cwd=str(ROOT))
    status_lines = [l for l in (st.stdout or "").splitlines() if l.strip()]
    res = {
        "status": "ok",
        "meta": {"note": "M435 read-only M5-V health check; 0 train/0 collect; no GUI/network/changes",
                 "seconds": round(time.time() - t0, 1)},
        "qgis_ping": ping,
        "qgis_canvas": canvas,
        "qgis_canonical": canonical,
        "leftover_processes": leftovers,
        "git_status_short": status_lines,
        "git_unpushed": int((unpushed.stdout or "0").strip() or 0),
        "verdict": "health-ok" if (canonical and not leftovers and isinstance(ping, dict) and ping.get("ok")) else "health-record-only",
    }
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("[ping]", json.dumps(ping, ensure_ascii=False))
    print("[canvas]", json.dumps(canvas, ensure_ascii=False))
    print("[canonical]", canonical, "leftovers", leftovers)
    print("[git_status_lines]", len(status_lines), status_lines[:10])
    print("[unpushed]", res["git_unpushed"])
    print("[verdict]", res["verdict"])


if __name__ == "__main__":
    main()
