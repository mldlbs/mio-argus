# M389 预注册（single-head v6 联合训练：M375 v4 扩展 near-target 配对 + M386 闭环 pre/post 110 张真实图像；固定 M375 留出 + M386 转移双评测；0 采集）

> 日期：2026-12-20（今日训练预算 12.0/600 分钟；采集 7、cap null；本步 **0 采集、训练计 1.0 分钟**（实际 GPU 时长记录））；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：M388 转移审计（signal-partial）：方向信号完美（动作符号 28/28=100%、Pearson 0.913）、no-op 100%（Δ=0），但 M385 single-head 在 M386 新截图上绝对 x 偏差 ~6.2–6.5 单位（pre/post x MAE 6.52/6.17）→ delta MAE 4.62。M386 提供 110 张带 Oracle x 标签的 pre/post 真实图像（28 动作步 +27 no-op），可加入训练以降低逐截图视觉偏差；M386 任务仅作训练、不进入固定 M375 留出集。
> `moves:` M5-V 训练数据引擎：把 M386 闭环 pre/post 视觉状态并入 single-head 策略训练，降低新截图上的绝对位置偏差，并在固定 M375 留出集 + M386 转移一致性上双评测。
> `expected_delta:` 训练数据：① M375 v4 真实截图 + M384 扩展 near-target 目标配对（old orig±8..48 + near Δx∈{−6,−4,−2,0,2,4,6}；train 479 对；固定留出 173 对不变）；② M386 闭环 27 选中 task 的 110 张 pre/post 图像（28 动作步 pre=x_before/post=x_after +27 no-op pre/post 同 x；每张图像按 task target_x 配 orig+near offsets（∈[6,214]）→ 约 800–900 训练对）；模型 `PixelPolicyInkscapeXOnly` **127,009 参数**；loss 1000·MSE(x/400)；seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、GPU；保存 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_v6_m389.pt` + `results/computer_use/m389_single_head_v6_joint.json`；
> 双评测：
> ① **固定 M375 留出集（173 对，6 tasks/10 截图）**：x MAE（SVG 单位）、dose exact/hit±1、near_target_exact、no_op_precision/recall、zero_true/zero_pred、逐 task/逐截图/距离分桶（与 M385 可比）；
> ② **M386 全部 55 对 pre/post 转移**：pred_x_pre/post MAE（vs Oracle x_before/x_after）、delta MAE、符号一致率、Pearson r；no-op |pred_delta|≤1 占比/平均 |Δ|；
> 判据：**3d-ok = 训练完成且两套评测完整产出**；采用规则：**v6 adopted = (M375 x MAE ≤1.3047) 或 (M386 pre/post x MAE 最小值 <6.1725×0.85 且 no-op |Δ|≤1 占比 ≥1.0)**；记录实际；不宣称 live 成功（live 留待 M390 单独报告）。
> `stop_rule:` 一次离线训练 ≤10 分钟（训练计 1.0 分钟），0 采集；固定 M375 留出集与目标配对；只用 M375/M386 真实图像（无合成图像）；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据
- M375 训练 479 对 + 留出 173 对（M385 同）；M386 110 图像（27 task）每图配 orig+near offsets 训练对；无合成图像。
- 模型/优化：single-head `PixelPolicyInkscapeXOnly` 127,009 参数；1000·MSE(x_norm)；seed 0；lr 3e-4 余弦 400 epochs；batch 32；grad clip 5；GPU。

## 2. 判定（锁定）
- **3d-ok**：训练完成且两套评测产出；adopted 规则如上；否则 3d-fail。
