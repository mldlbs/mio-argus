# M370 预注册（Sprint 2 Inkscape 像素策略 v1 离线训练；待 M369 数据采集后执行；本轮仅准备脚本/0 训练/0 采集）

> 日期：2026-12-20 准备（M369 采集因今日额度 2/2 满延期至 2026-12-21；本步仅写预注册+脚本，**0 训练、0 采集**）
> 背景：`M368` 锁定 Inkscape 对象水平位置任务：窗口截图像素 + 数值目标 x → 点击选中 rect + 方向键 ±2.0 SVG 单位/键；`M369` 脚本将采集 30 tasks 真实轨迹（每步前态窗口截图 196×124 RGB + x_before/target_x/action）。本步准备训练脚本，数据到位后运行。
> `moves:` M5-V 主场景多样性（Sprint 2）：在非地图/非 Electron 应用 Inkscape 训练像素-only 位置控制策略（输入截图+目标 x → 预测当前 rect x + 有符号方向键剂量）。
> `expected_delta:` 数据：M369 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/manifest.json`；按 **task 留出**（task_idx%5==0 的 6 tasks 验证，其余 24 tasks 训练）；每个采集步样本（图像 196×124 RGB + target_x/400 标量）额外配对目标 x' = x_before ± {16,32}（保持偶偏差与范围 [6,214]）→ 每步最多 5 个目标配对（同 QGIS 多目标设定；无合成图像增广）；标签：当前位置 x_before（回归，单位 SVG）与有符号剂量 d_signed=clamp(round((target_x'−x_before)/2),−15,15)（31 类，索引 d+15）；模型 129,024 参数 CNN（4 conv 16-32-64-64 + AdaptiveAvgPool(4×4) + FC64 + x 回归头 + 31 类有符号 dose 头；≤10^8 参数）；seed 0；Adam 1e-3；epochs 120；batch 32；GPU；指标：held-out 6 tasks 全部配对样本 x MAE（SVG 单位）、signed dose exact / hit±1（回归公式 `dose=clamp(round((target−x_hat)/2),−15,15)` 与分类头）、原目标子集指标；**learnable = held-out x MAE ≤2.0 单位 且 回归 signed dose exact hit ≥0.80；partial = x MAE ≤6.0 单位 或 dose ±1 hit ≥0.70；fail 其他**；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow/policy_inkscape_v1.pt` + JSON；0 采集、数据到位后训练计 1.0 训练分钟。
> `stop_rule:` 本步仅准备脚本/编译/文档，0 训练、0 采集（无 manifest 时脚本报错退出不训练）；数据到位后一次离线训练 ≤10 分钟（计 1.0 训练分钟），0 采集；固定 task 留出与 epochs=120，不用 held-out 调参；只用 M369 真实截图；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分（待 M369 产出）
- 来源：`sprint2_inkscape_arrow/manifest.json` tasks[].steps[]（png、x_before、target_x、action_dir/action_d）；仅当 summary.verdict ∈ {collected-ok, partial} 时训练脚本方可运行；
- 划分：task_idx%5==0（6 tasks）→ validation；其余 24 tasks → train；同 task 不跨集；
- 配对目标：对每个采集步，目标集合 {target_x 原值} ∪ {x_before±16, x_before±32 if 6≤t≤214}（最多 5）；动作标签由确定性 2.0 单位/键公式给出；图像仅 196×124 RGB 原图（无合成增广）。

## 2. 模型与训练
- `PixelPolicyInkscapeV1`：Conv(3→16,5,s2,p2)+ReLU → Conv(16→32,3,s2,p1)+ReLU → Conv(32→64,3,s2,p1)+ReLU → Conv(64→64,3,s2,p1)+ReLU → AdaptiveAvgPool(4×4) → flatten+[target_x/400] → Linear(1025,64)+ReLU → x_head Linear(64,1)（预测 SVG 单位 x）+ dose_head Linear(64,31)（signed d∈[−15,15] 类）；记录参数量；seed 0；Adam 1e-3；epochs 120；batch 32；GPU；loss = MSE(x_pred, x_before) + CE(dose_logits, d_signed+15)。

## 3. 离线评测
- Held-out 6 tasks 全部步×配对目标：x MAE（SVG 单位）、x_head 公式 dose exact/±1 hit、分类头 dose exact/±1 hit；原目标子集同样指标；
- 判定锁定：**learnable** = held-out x MAE ≤2.0 单位 且 公式 signed dose exact hit ≥0.80；**partial** = x MAE ≤6.0 单位 或 dose ±1 hit ≥0.70；**fail** 其他。

## 4. 边界
- 本步仅脚本准备（编译通过，0 训练/0 采集）；待 M369 采集后执行训练；随后 M371 live 像素-only 闭环评测（≤8 步、±2.0 单位容差、strong ≥8/10 & 10/10 恢复）；不宣称跨应用/成本；不重训 Florence。
