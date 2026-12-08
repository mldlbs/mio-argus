# 里程碑（机器可查）

> 配套 `docs/AUTONOMY.md`。每级必须有**可复现命令**与**判据文件**，否则不算达成。

| 级别 | 判据 | 现状 | 证据 |
|---|---|---|---|
| **M0** 单步定位 ≥ 2B | 216 清单「按目标」≥ UGround 42.1% | ✅ **47.8%** | `run a2_p3_768` + `score_by_target.py` |
| **M1** 指令条件化 | P5 口径 follow_rate ≥ 15%（**可见标签子集**） | **部分**：11 指令 47.1% / 53 指令 **19.3%** | `M1B_RESULTS.md` / `M1D_RESULTS.md` |
| **M2** 多步闭环 | 单应用、H=5、成功率 > 0（有真值验证） | ✅ **达成**：脚本 3/3；232M 微调 12/12（2px，离线）；真闭环 **24/24**（seeds 21–24，不重试）；H=1/2/4/6 全对；窗口平移 9/12 | `M2S_RESULTS.md` / `M2T_RESULTS.md` / `M2U_RESULTS.md` |
| **M3** 规模对照 | 10⁸ vs 10⁹–10¹⁰ 臂，同任务同判据 | **部分达成**：10⁸ 在 Tk 上 12/12（2px）> 2B/8B（7px）；**真实 GUI 上 10⁸ 0/192（结构性关闭：目标铺满整屏，裁剪只 1.17×）**；**(c) 成立（有条件）**：裁剪+抖动后 232M 33/36、34/36、34/36 vs 8B 23/36、11/36、9/36（H=1/2/4，n=36），比值 1.43→3.09→3.78；能力带：≤12 标签 92–94%，30 标签 42% | `M3H_RESULTS.md` / `M3I_RESULTS.md` / `M3J_RESULTS.md` / `M3G_RESULTS.md` / `CLAIMS_v2.md` C12–C13 |
| **M4** 终极 | 5 应用 / 20 步 / ≥ 大模型 80% / 成本 1/100 / 离线 | ❌ 差得远：单一 10⁸ 只覆盖 1 类界面；**已改为混合配置**（10⁸ 高置信 + UGround 回退），受控界面 12/12@1.0s、真实 GUI 40%@21s | `M4A_RESULTS.md` / `M4C_RESOLUTION_CEILING.md` / `E4_RESULTS.md` |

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
| 2026-12-06 | v1.1 | M2 达成（真闭环 24/24、H=1..6 全对）；M3 改为「Tk 上成立、真实 GUI 不成立、(c) 倾向不成立」；M4 指向 0.77B rung |
| 2026-12-08 | v1.3 | M3 更新：(c) 成立（裁剪+抖动，33/36 vs 23/36 等，比值 1.43→3.78）；能力带 12→30 标签由 92–94% 降到 42%；真实 GUI 结构性关闭 |
| 2026-12-07 | v1.2 | M4 改为混合配置（10⁸ 高置信 + UGround 回退）；C11 记录 AUROC 1.00 的分域路由 |
