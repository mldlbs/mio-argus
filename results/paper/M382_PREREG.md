# M382 预注册（Inkscape 像素策略 v4：合并 M374 v3 + M375 v4 全屏 392×248 有效轨迹训练，固定 M375 留出验证；0 采集）

> 日期：2026-12-20（今日训练预算 8.0/600 分钟；采集 6、cap null；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M377` v3（M375 v4 数据 285 样本、129,024 参数、lr 3e-4 余弦 400ep）离线 partial：留出 x MAE 1.7658 单位、dose exact 0.733/hit±1 0.819；live M379/M381 两次 strong 8/10（16/20；有效策略 episode 16/18=88.9%），失败模式均为 1 例 reset 选中失败 + 1 例 pred_x 偏差 ~4 单位导致 dose=0 死区。本步用额外真实 392×248 数据（M374 v3 全屏有效轨迹 17 tasks/28 steps，与 M375 同一固定 `5` 视口）合并 M375 v4 训练池（21 tasks/28 steps）→ 共 38 tasks/56 steps，留出集保持 M375 task%5==0（6 tasks/10 steps）与 M377 可比，目标降低留出 x MAE 至 ≤1.0。
> `moves:` M5-V 主场景多样性（Sprint 2）：扩充 Inkscape 像素策略真实训练数据（合并两轮 392×248 全屏轨迹）以降低 x 估计偏差、减少 live dose=0 死区。
> `expected_delta:` 训练池：M374 v3 manifest valid 且 window_rect 宽≥2000（17 tasks/28 steps）+ M375 v4 manifest valid 且 task_idx%5!=0（21 tasks/28 steps）= **38 tasks/56 steps**；验证固定：M375 v4 valid task_idx%5==0（6 tasks/10 steps）；配对目标 orig 及 x_before±{8,16,24,32,48}（∈[6,214]，最多 9/步）→ 训练样本（~500）；模型 `PixelPolicyInkscapeV2` 129,024 参数；输入 392×248 RGB + target_x/400；x 目标 x/400；loss=**1000·MSE(x_norm)**+CE(31 类 signed dose)；Adam **lr 3e-4** + CosineAnnealingLR(400, ηmin 1e-5)；epochs **400**；batch 32；grad clip 5；seed 0；GPU；指标：held-out x MAE（SVG 单位）、orig 子集 x MAE、x 头/cls 头 signed dose exact/hit±1/MAE；**learnable = held-out x MAE ≤1.0 单位 且 x 头 exact ≥0.80；partial = x MAE ≤2.0 单位 或 dose hit±1 ≥0.70；fail 其他**；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_inkscape_v4.pt` + `results/computer_use/m382_inkscape_pixel_policy_v4.json`；0 采集、训练 ≤1.0 分钟。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 M374/M375 真实 392×248 全屏截图（无合成图像增广）；固定验证集与 epochs=400，不用 held-out 调参；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- M374 v3 有效全屏 tasks（17/28 步）+ M375 v4 有效非留出 tasks（21/28 步）→ 训练；M375 v4 有效留出 tasks（task_idx%5==0，6/10 步）→ 验证；
- 配对目标同 M377：orig + x_before±{8,16,24,32,48} ∈[6,214]；标签 x_before/400 + signed dose。

## 2. 模型与训练
- 同 M377：PixelPolicyInkscapeV2（129,024 参数）、392×248 输入、归一化 x/400、loss 1000*MSE+CE、Adam 3e-4 余弦 400ep、batch32、grad clip5、seed0、GPU。

## 3. 离线评测
- 固定 M375 留出集（6 tasks/10 steps×配对目标）：x MAE 单位、orig 子集、xhead/clshead dose exact/hit±1/MAE；
- 判定锁定：**learnable** = x MAE ≤1.0 且 x 头 exact ≥0.80；**partial** = x MAE ≤2.0 或 dose hit±1 ≥0.70；**fail** 其他。

## 4. 边界
- 离线单留出集；0 采集；若 learnable/partial → M383 live 评测 v4（seed 4246 新任务，同 M379/M381 协议）；不重训 Florence。
