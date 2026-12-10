"""Drift check for the frozen status page: every headline number must literally appear in its cited file.

Usage: python experiments/paper/check_status_numbers.py
Exit code 0 when all pairs match, 1 otherwise.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RU = "results/computer_use/"
CHECKS = [
    ("12/12", RU + "M2S_RESULTS.md"),
    ("2px", RU + "M2S_RESULTS.md"),
    ("1.0s", RU + "M2U_RESULTS.md"),
    ("6/6", RU + "M2T_RESULTS.md"),
    ("47.8", "results/paper/CLAIMS_v2.md"),
    ("42.2", RU + "E10_CLAIM_PROVENANCE.md"),
    ("1.00", RU + "E4_RESULTS.md"),
    ("5.7%", RU + "E7_ROUTER_ERRORS.md"),
    ("29.2%", RU + "E9_SLOW_ARM.md"),
    ("1.16", RU + "M3C_RESULTS.md"),
    ("0.09", RU + "M3E_RESULTS.md"),
    ("3.17", RU + "M3H_RESULTS.md"),
    ("3.78", RU + "M3I_RESULTS.md"),
    ("64%", RU + "M3Q_RESULTS.md"),
    ("41%", RU + "M3S_CROP_AUDIT.md"),
    ("1.38", RU + "M3H_RESULTS.md"),
    ("4.9", RU + "M4A_RESULTS.md"),
    ("14.3", "results/paper/M4A_PREREG.md"),
    ("CUDA", RU + "M4C_RESOLUTION_CEILING.md"),
]
DOCS = ["results/paper/PROJECT_STATUS.md", "results/paper/CLAIMS_v2.md",
        "docs/MIO_CLICK.md", "docs/HYBRID_GUIDE.md"]


def check_numbers():
    bad = []
    for num, doc in CHECKS:
        p = ROOT / doc
        if not p.exists() or num not in p.read_text(encoding="utf-8", errors="replace"):
            bad.append((num, doc))
    return bad


def check_refs():
    import re
    pat = re.compile(r"`([A-Za-z0-9_./\\-]+\.(?:json|md|py|pth))`")
    missing = {}
    for d in DOCS:
        p = ROOT / d
        if not p.exists():
            continue
        for ref in {m.group(1) for m in pat.finditer(p.read_text(encoding="utf-8"))}:
            cands = [ROOT / ref, ROOT / "results/computer_use" / ref,
                     ROOT / "results/paper" / ref, ROOT / "docs" / ref,
                     ROOT / "experiments/computer_use" / ref]
            if not any(c.exists() for c in cands):
                missing.setdefault(d, []).append(ref)
    return missing


def main():
    bad = check_numbers()
    missing = check_refs()
    if bad:
        print("MISMATCH:", bad)
    if missing:
        for d, refs in missing.items():
            print(f"MISSING in {d}: {sorted(refs)[:8]}")
    if not bad and not missing:
        print(f"OK: {len(CHECKS)} numbers and every cited file verified")
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
