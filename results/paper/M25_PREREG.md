# M25 预注册：**20 标签、5×4** —— 把步数上限从 12 抬到 20

> 日期：2026-12-13（代码就绪；**采集等 12-14 预算重置**——今日 2/2 已满）
> 闸门：`moves: max_steps_at_80 12 → 20`；`expected_delta: 每步 ≥90% ⇒ H=20 ≥80%`；
> `stop_rule: 若 20 标签把每步压到 <90%（像 30 标签那样退化），记为"标签数 vs 步长"权衡并停`

## 1. 为什么必须加标签

`M24` 发现任务序列是**无放回排列** ⇒ **步数上限 = 标签数**。
12 标签应用最多 12 步（实测 96%），30 标签应用能到 20 步但每步只有 85%（0.85²⁰≈4%）。
⇒ 20 步需要 **≥20 标签 且 每步 ≥90%**，现在两条线各缺一半。

## 2. 设计

| 项 | 值 |
|---|---|
| 词表 | `third20`（20 个不同词：Attach/Detach/Lock/Unlock/Pin/Unpin/Sort/Reverse/Expand/Collapse/Centre/Rotate/Align/Distribute/Snap/Offset/Mirror/Trim/Split/Join） |
| 网格 | **5×4**（20 格；`ch = 440//4 = 110px`，**行距仍是已知可训的 110**） |
| 控件 | `radio`（沿用 app #3，已证可训） |
| 字号 | 11 |
| 裁剪 | follow 1000×520（与 4×3 / 3×4 同量级） |
| 数据 | 9 训练布局（500–508）+ 2 留出（509/510）+ 12 评测布局（600–611），12 对/布局 |

代码已就绪：`--labelset third20 --grid 5x4 --widgets radio` 渲染 **20 个按钮**（x 251–1099、y 266–631）。

## 3. 判据（锁定）

| 观测 | 判定 |
|---|---|
| **H=1 每步 ≥90%**（eval 240 点击） | 20 标签没破坏"每步"⇒ 再测 H=20 |
| 每步 80–90% | 退化开始；H=20 预期 0.85²⁰≈4%，**不测长步长**，记为权衡点 |
| 每步 <80% | 20 标签已超出能力带（与 30 标签同现象）⇒ 记录，停止该路线 |

**H=20 的门槛**：整任务 ≥80%（n=12 分批，CI ±16pt）。

## 4. 风险

1. 20 格 5×4 的 cell 尺寸约 196×110，比 12 标签（245×146）小，字更挤；
2. 120×48 的固定 rect 与 196×110 的 cell 不匹配（rect 比 cell 小很多）⇒ 标签点仍在 cell 内，
   但**命中判据是应用自己的回调**，所以只影响 loc-token 的精度要求（更严）；
3. 单 seed。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-13 | v1.0 | 预注册：third20 词表 + 5×4（行距 110）+ radio；先测 H=1 每步 ≥90% 再决定是否测 H=20；采集等预算重置 |

## 6. 运行卡（12-14 预算重置后照抄，两步）

```powershell
# 1) 采集：12 训练布局 (500-511) + 2 留出 (512/513) + 12 评测布局 (600-611)，每个布局 20 对
$env:PYTHONPATH='experiments\computer_use\timm_stub'
python experiments/computer_use/m2_loop_tk.py --collect artifacts/computer_use_inloop/tk_third20/demo.json `
  --labelset third20 --grid 5x4 --widgets radio --font 11 --jitter 30 --seed 500 --pos 120,120
# （评测集同样采集到 eval_third20/demo.json，seeds 600-611）

# 2) 训练（约 8 分钟）
python experiments/computer_use/finetune_florence_tk.py --dataset tk_third20 `
  --crop 120,200,1000,520 --crop-follow --seed 500

# 3) 先测 H=1 每步（判据 ≥90% 才允许测 H=20）
python experiments/computer_use/m3e_online.py --arm florence --policy fast `
  --ckpt artifacts/computer_use_inloop/florence_tk_third20/final.pth `
  --crop 120,200,1000,520 --crop-follow --app-grid 5x4 --app-widgets radio --app-jitter 30 `
  --horizon 1 --trials 12 --seed 600 --labelset third20 --out results/computer_use/m25_h1.json
```

**记录**：20 标签 5×4 的行距是 440//4 = **110px**（≈212 loc 单位，在安全带内）；
若 `check_crop_fit` 对新数据集报 FAIL，先修裁剪再采集。

## 7. v1.1 补充（2026-12-13 20:0x 采集前检查）：**必须显式 `--jitter 30`**

5×4 的 `ch = 440//4 = 110px`，而应用默认抖动是 `jx 0..90, jy 0..60`，按钮高约 52px
⇒ **默认抖动下 `60 + 52 = 112 > 110`，相邻行会物理重叠**，正是 `M19` 判为"布局无效"的 2×6 失败机制。

已加 `--jitter N`（两轴同上限），并做重叠机检（9 个 seed：500–505、600、605、611）：

| 检查 | 结果 |
|---|---|
| 任意两目标"水平距离 <120px 且垂直距离 <52px" | **0 对（9/9 seed）** |
| `--jitter 0` 的行位置 | 255 / 365 / 475 / 585（**pitch 110，干净 4 行**） |
| `--jitter 30` 最坏情形 | 30 + 52 = **82 < 110** ⇒ 不可能重叠 |

⇒ `M25` 的采集/评测命令一律带 **`--jitter 30`**；运行卡已同步。
默认抖动保持不变（其他历史数据集依赖它，不回溯修改）。

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-13 | v1.1 | 加 `--jitter`；5×4 必须用 30（默认 60 会重叠）；9 seed 重叠机检通过 |

## 8. v1.2 补充（2026-12-13 16:1x）：**采集器原本不转发 `--jitter`**

预演时发现 `m2_loop_tk.py` 只转发 `--grid/--widgets/--skin/--sparse/--font`，
**没有 `--jitter`** ⇒ 运行卡里的 `--jitter 30` 会被忽略（或直接报未知参数），
即"按运行卡执行也会退回默认抖动、行再次重叠"。

已加 `--jitter`（默认 -1 = 应用默认）并转发；端到端预演（1 个布局、写到临时路径，**不进正式数据集**）：

| 检查 | 结果 |
|---|---|
| 应用拉起 | 按钮 **20 个**，标签集 third20 全对 |
| 采集行数 | **20 行**，每行含 `params.x/y` 与 `meta.rect` |
| 重叠（`dx<120 且 dy<48`） | **0 对** |
| 产物位置 | 临时目录（用于验证），正式路径留给 12-14 |

⇒ 运行卡现在可照抄；正式采集仍等 12-14 预算。

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-13 | v1.2 | 采集器补 `--jitter` 转发；端到端预演 20 行、0 重叠 |
