"""L0 夜间体检：只做可机检、可判真假的事，FAIL 才值得人看。

设计原则（见 docs/RESEARCH_PORTFOLIO.md）：
  - 不调模型、不占 GPU、不联网、不写代码；
  - 每项检查是二元的 PASS/FAIL/SKIP；
  - 事实追加进 results/paper/LEDGER.json（按签名去重，不重复记同一条）；
  - 任一 FAIL → 退出码 1（供 automation 判断是否升级）。

用法：
    python experiments/paper/nightly_audit.py            # 全量检查
    python experiments/paper/nightly_audit.py --fast     # 跳过 pytest
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "results/paper/LEDGER.json"
REPORT = ROOT / "results/paper/NIGHTLY_AUDIT_LATEST.md"
CKPT_DIR = ROOT / "artifacts/checkpoints"
G6_DIR = ROOT / "results/computer_use"


def sh(args, timeout=600):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


# ------------------------------------------------------------------ checks ---
def check_git():
    _, dirty = sh(["git", "status", "--porcelain"])
    _, ahead = sh(["git", "rev-list", "--count", "origin/master..HEAD"])
    n_dirty = len([l for l in dirty.splitlines() if l.strip()])
    n_ahead = int(ahead.strip() or 0)
    status = "PASS" if n_ahead == 0 else "FAIL"
    return {"id": "git_sync", "status": status,
            "detail": f"未提交={n_dirty} 未推送={n_ahead}",
            "fact": f"unpushed={n_ahead}" if n_ahead else None}


def check_leak():
    """新数据集是否把坐标写进了指令。"""
    code, out = sh([sys.executable, "experiments/computer_use/audit_data_leak.py",
                    "--out", "results/computer_use/data_leak_audit.json"])
    leaked = re.findall(r"^(\S+\.json)\s+\d+\s+\d+\s+1\.000\s+LEAKED", out, re.M)
    return {"id": "data_leak", "status": "PASS" if not leaked else "FAIL",
            "detail": f"leaked={leaked}" if leaked else "无新泄露",
            "fact": f"leaked dataset: {','.join(leaked)}" if leaked else None}


def check_g6():
    """每个 checkpoint 必须已跑 G6，或在 G6_COVERAGE.json 里有明确豁免理由。"""
    if not CKPT_DIR.exists():
        return {"id": "g6_coverage", "status": "SKIP", "detail": "无 checkpoint 目录",
                "fact": None}
    cov_path = ROOT / "results/paper/G6_COVERAGE.json"
    cov = json.loads(cov_path.read_text(encoding="utf-8")) if cov_path.exists() else {}
    tested, skipped = cov.get("tested", {}), cov.get("skipped", {})
    ckpts = sorted(p.stem for p in CKPT_DIR.glob("*.pth"))
    missing = [c for c in ckpts if c not in tested and c not in skipped]
    ignored = sorted(k for k, v in tested.items() if v.get("verdict") == "IMAGE_IGNORED")
    detail = (f"{len(tested)} tested / {len(skipped)} skipped / {len(missing)} missing"
              f"（共 {len(ckpts)}）；IMAGE_IGNORED {len(ignored)} 个")
    fact = None
    if missing:
        fact = f"checkpoints without G6: {','.join(missing[:8])}"
    elif ignored:
        fact = f"IMAGE_IGNORED checkpoints: {','.join(ignored)}"
    return {"id": "g6_coverage", "status": "PASS" if not missing else "FAIL",
            "detail": detail, "fact": fact, "missing": missing}


def check_crop_fit():
    """每个数据集在它被使用的裁剪框下，必须装得下全部点击目标。

    存在的理由：30 标签全部实验都用 --crop 120,120,1000,520，而按钮并集是 1021x459，
    最右列/最下行落在框外 —— 评测时那些按钮根本不在模型输入里（`M3S_CROP_AUDIT.md`）。
    这类错误不会有报错，只会悄悄压低成绩，所以必须机检。
    """
    reg = ROOT / "results/paper/CROP_REGISTRY.json"
    if not reg.exists():
        return {"id": "crop_fit", "status": "SKIP", "detail": "无 CROP_REGISTRY.json", "fact": None}
    pairs = json.loads(reg.read_text(encoding="utf-8")).get("pairs", [])
    bad = []
    for p in pairs:
        cmd = [sys.executable, "experiments/computer_use/check_crop_fit.py",
               "--data", p["data"], "--crop", p["crop"]]
        if p.get("mode") == "per-shot":
            cmd.append("--per-shot")
        code, out = sh(cmd)
        if code != 0:
            m = re.search(r"(\d+) (?:targets outside|labels fall outside)", out)
            bad.append(f"{Path(p['data']).parent.name}@{p['crop']}({m.group(1) if m else '?'})")
    detail = f"{len(pairs)} 对数据集/裁剪框已核验" if not bad else f"装不下：{bad}"
    return {"id": "crop_fit", "status": "PASS" if not bad else "FAIL",
            "detail": detail,
            "fact": f"crop excludes targets: {','.join(bad)}" if bad else None}


def check_label_health():
    """跑训练同款标签代码，验证"标签解码回像素"后仍指向正确的按钮。

    存在的理由：裁剪框放错位置时不会有任何报错——标签只是被 clamp 到边界，
    训练照常进行，成绩悄悄变低（`M3S_CROP_AUDIT.md`：旧 30 标签配方的标签误差
    中位 52px / p90 326px）。判据用按钮垂直半高 24px 作阈值。
    """
    reg = ROOT / "results/paper/CROP_REGISTRY.json"
    if not reg.exists():
        return {"id": "label_health", "status": "SKIP", "detail": "无 CROP_REGISTRY.json", "fact": None}
    pairs = json.loads(reg.read_text(encoding="utf-8")).get("pairs", [])
    bad = []
    for p in pairs:
        cmd = [sys.executable, "experiments/computer_use/finetune_florence_tk.py",
               "--dataset", p["dataset"], "--mode", "labels", "--crop", p["crop"],
               "--crop-jitter", str(p.get("jitter", 0))]
        if p.get("mode") == "per-shot":
            cmd.append("--crop-follow")
        code, out = sh(cmd)
        m = re.search(r"labels:train\] label error px: median=(\d+) p90=(\d+) max=(\d+)", out)
        if not m:
            # 纯评测集没有 train 行（train 为空），退回到 val 那一行
            m = re.search(r"labels:val\] label error px: median=(\d+) p90=(\d+) max=(\d+)", out)
        if code != 0 or not m:
            bad.append(f"{p['dataset']}(no-output)")
            continue
        p90 = int(m.group(2))
        if p90 > 24:
            bad.append(f"{p['dataset']}(p90={p90}px)")
    detail = f"{len(pairs)} 个数据集的标签误差已核验（阈值 p90<=24px）" if not bad else f"标签错位：{bad}"
    return {"id": "label_health", "status": "PASS" if not bad else "FAIL",
            "detail": detail,
            "fact": f"label error too large: {','.join(bad)}" if bad else None}


def check_tests():
    code, out = sh([sys.executable, "-m", "pytest", "-q"], timeout=900)
    m = re.search(r"(\d+) passed(?:, (\d+) failed)?(?:, (\d+) error)?", out)
    if not m:
        return {"id": "tests", "status": "SKIP", "detail": "无法解析 pytest 输出",
                "fact": None}
    counts = {"passed": int(m.group(1)), "failed": int(m.group(2) or 0),
              "errors": int(m.group(3) or 0)}
    base_path = ROOT / "results/paper/TEST_BASELINE.json"
    if not base_path.exists():
        base_path.write_text(json.dumps(counts, indent=1), encoding="utf-8")
        return {"id": "tests", "status": "SKIP",
                "detail": f"建立基线 {counts}", "fact": None, "counts": counts}
    base = json.loads(base_path.read_text(encoding="utf-8"))
    bad_now = counts["failed"] + counts["errors"]
    bad_base = base.get("failed", 0) + base.get("errors", 0)
    status = "PASS" if bad_now <= bad_base else "FAIL"
    return {"id": "tests", "status": status,
            "detail": f"passed={counts['passed']} failed={counts['failed']} "
                      f"error={counts['errors']}（基线 {base.get('failed',0)}/{base.get('errors',0)}）",
            "fact": (f"tests regressed: failed+error {bad_base}->{bad_now}" if status == "FAIL"
                     else None), "counts": counts}


def check_ledger_age(ledger):
    if not ledger["facts"]:
        return {"id": "ledger_fresh", "status": "SKIP", "detail": "账本为空", "fact": None}
    last = max(f["ts"] for f in ledger["facts"])
    days = (time.time() - last) / 86400
    return {"id": "ledger_fresh",
            "status": "PASS" if days < 7 else "FAIL",
            "detail": f"最后一条事实 {days:.1f} 天前",
            "fact": f"ledger stale {days:.1f} days" if days >= 7 else None}


# ------------------------------------------------------------------ ledger ---
def load_ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"version": 1, "facts": []}


def append_facts(ledger, checks):
    known = {f["sig"] for f in ledger["facts"]}
    added = 0
    for c in checks:
        if not c.get("fact"):
            continue
        sig = hashlib.sha1(c["fact"].encode("utf-8")).hexdigest()[:16]
        if sig in known:
            continue
        ledger["facts"].append({"id": f"f{len(ledger['facts'])+1:04d}", "sig": sig,
                                "check": c["id"], "fact": c["fact"], "ts": time.time(),
                                "date": time.strftime("%Y-%m-%d %H:%M")})
        known.add(sig)
        added += 1
    if added == 0:
        # 健康的一天也要留痕，否则"没有问题"会把账本拖到过期而误报 FAIL
        day = time.strftime("%Y-%m-%d")
        fact = f"audit clean {day}"
        sig = hashlib.sha1(fact.encode("utf-8")).hexdigest()[:16]
        if sig not in known:
            ledger["facts"].append({"id": f"f{len(ledger['facts'])+1:04d}", "sig": sig,
                                    "check": "audit_clean", "fact": fact, "ts": time.time(),
                                    "date": time.strftime("%Y-%m-%d %H:%M")})
            added = 1
    return added


def load_acks():
    """已确认的事实（避免同一个 FAIL 每天刷屏）。格式：
    {"acked": [{"check": "data_leak", "match": "子串", "reason": "...", "date": "..."}]}
    """
    p = ROOT / "results/paper/LEDGER_ACK.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("acked", [])
    except Exception:                                        # noqa: BLE001
        return []


def apply_acks(checks, acks):
    for c in checks:
        if c["status"] != "FAIL" or not c.get("fact"):
            continue
        for a in acks:
            if a.get("check") == c["id"] and a.get("match", "\0") in c["fact"]:
                c["status"] = "ACK"
                c["detail"] = f"{c['detail']}（已确认：{a.get('reason', '')[:40]}）"
                break
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="跳过 pytest")
    args = ap.parse_args()

    ledger = load_ledger()
    checks = [check_git(), check_leak(), check_g6(), check_crop_fit(), check_label_health(),
              check_ledger_age(ledger)]
    if not args.fast:
        checks.append(check_tests())
    checks = apply_acks(checks, load_acks())

    added = append_facts(ledger, checks)
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=1), encoding="utf-8")

    fails = [c for c in checks if c["status"] == "FAIL"]
    lines = [f"# 夜间体检 {time.strftime('%Y-%m-%d %H:%M')}", "",
             f"检查 {len(checks)} 项，FAIL {len(fails)} 项，新增事实 {added} 条", "",
             "| 检查 | 结果 | 详情 |", "|---|---|---|"]
    for c in checks:
        lines.append(f"| {c['id']} | {c['status']} | {c['detail']} |")
    if fails:
        lines += ["", "## 需要人看", ""] + [f"- **{c['id']}**: {c['detail']}" for c in fails]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n".join(lines))
    print(f"\n[ledger] {len(ledger['facts'])} 条事实（本次 +{added}）")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
