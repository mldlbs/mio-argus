# M377 预注册（Inkscape 像素策略 v3 重训：归一化 x/400 目标 + 更密目标配对 + lr 3e-4 余弦 400 epochs + 梯度裁剪；M375 v4 数据 392×248；0 采集）

> 日期：2026-12-20（今日训练预算 7.0/600 分钟；采集 6、cap null；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M376` v2（392×248、133 样本、原始单位 MSE、lr 1e-3、120 epochs）训练不稳（loss 13597→259→331）→ 留出 x MAE 9.8611、fail_no_signal。本步稳定优化与增样本重训 v3：目标归一化 x/400，配对目标扩展为 orig + x_before±{8,16,24,32,48}（最多 9 个/步），loss=1000·MSE(x_norm)+CE(dose)，Adam 3e-4 + cosine 400 epochs + grad clip 5。
> `moves:` M5-V 主场景多样性（Sprint 2）：用归一化损失/密集目标配对/低 lr 余弦稳定训练 392×248 Inkscape 像素策略 v3，修复 v2 未收敛。
> `expected_delta:` 数据同 M375 v4（`sprint2_inkscape_arrow_v4/manifest.json`，collected-ok；train 21 tasks/28 steps，val 6 tasks/10 steps）；配对目标 orig 及 x_before±{8,16,24,32,48}（∈[6,214]，最多 9 个/步）→ 训练样本数（约 200+）；模型 `PixelPolicyInkscapeV2` 结构（129,024 参数；x_head 输出 **x/400**，评测乘回 400）；loss = **1000·MSE(x_norm)** + CE(31 类 signed dose)；Adam **lr=3e-4** + CosineAnnealingLR(T_max=400, eta_min=1e-5)；epochs **400**；batch 32；梯度裁剪 max_norm=5；seed 0；GPU；指标：held-out x MAE（SVG 单位）、orig 子集 x MAE、x 头/cls 头 signed dose exact/hit±1/MAE；**learnable = held-out x MAE ≤1.0 SVG 单位 且 x 头 signed dose exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v3.pt` + `results/computer_use/m377_inkscape_pixel_policy_v3.json`；0 采集、训练 ≤1.0 分钟。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 M375 v4 真实截图（无合成图像增广）；固定 task 留出与 epochs=400，不用 held-out 调参；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- 来源：`sprint2_inkscape_arrow_v4/manifest.json`（summary.verdict ∈ {collected-ok, partial}）；valid tasks 进入样本；
- 划分：task_idx%5==0（6 tasks/10 steps）验证；其余 21 有效 tasks/28 steps 训练；
- 配对目标：每步 {orig target_x} ∪ {x_before ± 8/16/24/32/48 if ∈[6,214]}（去重，最多 9）；标签 x_before/400（回归）+ signed_dose=clamp(round((target−x_before)/2),−15,15)（31 类）。

## 2. 模型与训练
- 同 M376 结构：4 conv(16-32-64-64)+AdaptiveAvgPool(4×4)+FC64+x_head+dose_head(31)；129,024 参数；输入 392×248 RGB + target_x/400；
- Adam 3e-4；CosineAnnealingLR T_max=400 eta_min=1e-5；epochs=400；batch=32；loss=1000*MSE(x_norm)+CE；clip_grad_norm 5；seed 0；GPU。

## 3. 离线评测
- Held-out 6 tasks 全部步×配对目标：x MAE（SVG 单位；pred_x=pred_norm×400）、orig 子集、x 头/cls 头 signed dose exact/hit±1/MAE；
- 判定锁定：**learnable** = x MAE ≤1.0 单位 且 x 头 exact hit ≥0.80；**partial** = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；**fail** 其他。

## 4. 边界
- 离线单留出 task 划分；0 采集；若 learnable/partial → M378 live 评测（392×248 输入、固定 `5` 视口、10 新任务）；不重训 Florence。
