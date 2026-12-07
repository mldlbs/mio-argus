"""Deliverable functional check (maintenance): both mio_click arms answer on a stable screenshot.

Uses one QGIS screenshot that lives in the repo, so it does not depend on temp files.
- arm A (patch) must return a point;
- arm B with --route must return accepted=false plus a fallback (out-of-domain refusal),
  which exercises the model + router without needing a supported-domain image.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / "artifacts/computer_use_inloop/qgis/w27_r01/shots/0012_pre.png"
INSTR = "Click the 'Customize…' button"
OUT_A = ROOT / "results/computer_use/maint_armA.json"
OUT_B = ROOT / "results/computer_use/maint_armB.json"


def run(cmd):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "experiments/computer_use/timm_stub")
    env["TRANSFORMERS_OFFLINE"] = "1"
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=str(ROOT), env=env)
    return p


def main():
    if not IMG.exists():
        print("FAIL: fixture image missing:", IMG)
        return 1

    p = run([sys.executable, "experiments/computer_use/mio_click.py", "--arm", "patch",
             "--image", str(IMG), "--instruction", INSTR, "--screen", "2560x1440",
             "--out", str(OUT_A)])
    ok_a = OUT_A.exists() and "point_px" in json.loads(OUT_A.read_text(encoding="utf-8"))
    print("armA:", "OK" if ok_a else f"FAIL ({p.stderr[-160:]})")

    env_py = ROOT / "artifacts/audit_env/Scripts/python.exe"
    if not env_py.exists():
        print("armB: SKIP (audit_env missing)")
        return 0 if ok_a else 1
    p = run([str(env_py), "experiments/computer_use/mio_click.py", "--arm", "florence",
             "--route", "--image", str(IMG), "--instruction", INSTR, "--screen", "2560x1440",
             "--out", str(OUT_B)])
    d = json.loads(OUT_B.read_text(encoding="utf-8")) if OUT_B.exists() else {}
    ok_b = ("accepted" in d) and (d["accepted"] is False) and bool(d.get("fallback"))
    print("armB:", "OK" if ok_b else f"FAIL (accepted={d.get('accepted')}, {p.stderr[-160:]})")

    print("DELIVERABLE:", "OK" if (ok_a and ok_b) else "FAIL")
    return 0 if (ok_a and ok_b) else 1


if __name__ == "__main__":
    sys.exit(main())
