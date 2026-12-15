"""Run the same 2-epoch training twice with --deterministic and compare the logged losses (M101)."""
import re
import subprocess
from pathlib import Path

ROOT = Path(r"D:\work\code\nanoGPT")
PY = str(ROOT / "artifacts/audit_env/Scripts/python.exe")
TRAIN = str(ROOT / "experiments/computer_use/finetune_florence_tk.py")
TMP = Path(r"C:\Users\gf191\AppData\Local\Temp\opencode")

vals = {}
for tag in ("a", "b"):
    log = TMP / f"det_{tag}.log"
    cmd = [PY, TRAIN, "--mode", "train", "--dataset", "tk_distinct2",
           "--crop", "161,227,1072,508", "--crop-follow", "--seed", "2",
           "--epochs", "2", "--deterministic", "1",
           "--work", f"artifacts/computer_use_inloop/det_{tag}"]
    with open(log, "w", encoding="utf-8") as fh:
        subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=str(ROOT))
    text = log.read_text(encoding="utf-8", errors="replace")
    got = {}
    for m in re.finditer(r"\[ep (\d+)\] loss=([0-9.]+)", text):
        got[int(m.group(1))] = float(m.group(2))
    vals[tag] = got
    print(f"{tag}: " + ", ".join(f"ep{k}={v}" for k, v in sorted(got.items())))
    if "[det]" in text:
        print(f"{tag}: deterministic flag acknowledged")

if vals["a"] and vals["b"]:
    for ep in sorted(set(vals["a"]) & set(vals["b"])):
        a, b = vals["a"][ep], vals["b"][ep]
        rel = abs(a - b) / max(abs(a), 1e-9)
        print(f"ep{ep}: a={a} b={b} absdiff={abs(a - b):.6g} rel={rel:.2e}")
