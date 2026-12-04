# 里程碑（机器可查）

> 配套 `docs/AUTONOMY.md`。每级必须有**可复现命令**与**判据文件**，否则不算达成。

| 级别 | 判据 | 现状 | 证据 |
|---|---|---|---|
| **M0** 单步定位 ≥ 2B | 216 清单「按目标」≥ UGround 42.1% | ✅ **47.8%** | `run a2_p3_768` + `score_by_target.py` |
| **M1** 指令条件化 | P5 口径 follow_rate ≥ 15%（**可见标签子集**） | **部分**：11 指令 47.1% / 53 指令 **19.3%** | `M1B_RESULTS.md` / `M1D_RESULTS.md` |
| **M2** 多步闭环 | 单应用、H=5、成功率 > 0（有真值验证） | **机制 ✅ / 策略 ✅（新增）**：脚本 3/3；随机布局 220M 0/12，但 **232M 微调后 12/12（2px）**；闭环尚未接该臂 | `M2_TK_RESULTS.md` / `M2S_RESULTS.md` |
| **M3** 规模对照 | 10⁸ vs 10⁹–10¹⁰ 臂，同任务同判据 | **部分：10⁹ ✅ / 10¹⁰ ❌** | `M3A_RESULTS.md`（27.1% vs 18.6%） |
| **M4** 终极 | 5 应用 / 20 步 / ≥ 大模型 80% / 成本 1/100 / 离线 | ❌ | — |

## 判定命令（可复制）

```powershell
# M0
python experiments/computer_use/eval_resolution.py --env real --res 768 `
  --ckpt artifacts/checkpoints/inloop_p3_patch768.pth --head patch `
  --out results/computer_use/a2_p3_768.json
python experiments/computer_use/score_by_target.py --pred results/computer_use/a2_p3_768.json

# M1
python experiments/computer_use/eval_instruction_pairs.py `
  --ckpt <ckpt> --head patch --res 768 --out results/computer_use/instruction_pairs_<tag>.json
```

## 每级的前置

| 级别 | 前置 |
|---|---|
| M1 | 足够大的「同屏多目标、文本可区分」数据（≥1000 对 / ≥50 屏），或换成指令可判的任务族 |
| M2 | 真值验证器（终局状态可机械判定）+ 多步 runner |
| M3 | 一个能出坐标的 10⁹–10¹⁰ 臂 |
| M4 | M1–M3 全绿 + 部署封装 |

## 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-02 | v1.0 | 五级里程碑与判定命令；M0 已达成、M1 阻塞在数据 |
