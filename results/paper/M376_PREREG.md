# M376 预注册（Inkscape 像素策略 v2 离线训练：392×248 输入，M375 v4 数据，129,024 参数同架构；本轮仅准备脚本/0 训练）

> 日期：2026-12-20 准备（防抖动 `last_run` <20 分钟 → 本轮只准备预注册+脚本，**0 训练、0 采集**；下一轮执行）
> 背景：M375 v4 采集 collected-ok 27/30（38 步、38 张 392×248 PNG，固定 `5` Zoom Page 全屏视口、all dx exact）；M371 v1（196×124 输入）live fail 4/10 根因是 x 估计偏差 4–8 单位与视口/截图噪声。本步用干净 392×248 数据训练 v2，目标留出 x MAE ≤1.0 SVG 单位（≤0.5 键）。
> `moves:` M5-V 主场景多样性（Sprint 2）：提高分辨率与干净视口数据训练 Inkscape 像素策略 v2，修复 v1 live 失败（x 偏差/dose=0 死区）。
> `expected_delta:` 数据：`artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/manifest.json`（collected-ok；27 有效 tasks/38 步；task_idx%5==0 留出 6 tasks（均有效），其余 21 有效 tasks 训练）；每步图像 **392×248 RGB** + target_x/400，配对目标 orig 及 x_before±16/±32（∈[6,214]）；标签 x_before（SVG 单位回归）+ 31 类 signed dose（−15..+15）；模型 `PixelPolicyInkscapeV2`（4 conv 16-32-64-64 + AdaptiveAvgPool(4×4) + FC64 + x 回归头 + 31 类 dose 头；**129,024 参数** ≤10^8）；seed 0；Adam 1e-3；epochs 120；batch 32；GPU；loss = MSE(x_pred, x_before) + CE(dose_logits, signed_dose+15)；指标：held-out 6 tasks 全部配对样本 x MAE（SVG 单位）、原目标子集 x MAE、x 头/cls 头 signed dose exact/hit±1/MAE；**learnable = held-out x MAE ≤1.0 SVG 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v2.pt` + `results/computer_use/m376_inkscape_pixel_policy_v2.json`；0 采集、执行时训练计 1.0 训练分钟。
> `stop_rule:` 本轮仅准备/编译/文档，0 训练/0 采集（缺 manifest/verdict 不可用则脚本退出不训练）；执行时一次离线训练 ≤10 分钟（计 1.0 训练分钟），0 采集；固定 task 留出与 epochs=120，不用 held-out 调参；只用 M375 真实截图；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- 来源：`sprint2_inkscape_arrow_v4/manifest.json`（summary.verdict ∈ {collected-ok, partial} 方可训练）；仅含 steps 的 valid tasks 进入样本；
- 划分：task_idx%5==0（6 tasks）→ validation；其余（21 有效 tasks）→ train；同 task 不跨集；
- 配对目标：每采集步目标集合 {orig target_x} ∪ {x_before±16, x_before±32 if 6≤t≤214}；动作标签由确定性 2.0 单位/键公式 `signed_dose=clamp(round((target_x−x_before)/2),−15,15)`；图像仅 392×248 RGB 原图（无合成图像增广）。

## 2. 模型与训练
- `PixelPolicyInkscapeV2`：Conv(3→16,5,s2,p2)+ReLU → Conv(16→32,3,s2,p1)+ReLU → Conv(32→64,3,s2,p1)+ReLU → Conv(64→64,3,s2,p1)+ReLU → AdaptiveAvgPool(4×4) → flatten+[target_x/400] → Linear(1025,64)+ReLU → x_head Linear(64,1) + dose_head Linear(64,31)；129,024 参数；seed 0；Adam 1e-3；epochs 120；batch 32；GPU。

## 3. 离线评测
- Held-out 6 tasks 全部步×配对目标：x MAE（SVG 单位）、x 头公式 signed dose exact/±1 hit、分类头 signed dose exact/±1 hit；原目标子集同样指标；
- 判定锁定：**learnable** = held-out x MAE ≤1.0 单位 且 x 头 signed dose exact hit ≥0.80；**partial** = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；**fail** 其他。

## 4. 边界
- 本轮仅脚本准备（编译通过，0 训练/0 采集）；执行后若 learnable/partial → M377 live 评测（392×248 输入、固定 `5` 视口、10 新任务、≤8 步、±2.0 容差、strong ≥8/10）；不宣称跨应用/成本；不重训 Florence。
