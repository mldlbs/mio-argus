# M385 结果：Sprint 3C 单头 vs 双头消融 **3c-ok**——single-head 略优（x MAE 1.3047 vs 1.4858；hit±1 0.925 vs 0.844），但 near_target_exact 与 no_op_precision 均仅 0.5（逐截图呈双峰 5 好 5 坏）

> 日期：2026-12-20　预注册：`M385_PREREG.md`（3c-ok = 两模型同数据训练且完整对比表产出含 near_target_exact/no_op_precision/逐截图/task/距离分桶；偏好 single 若 x MAE≤dual 且 near_exact≥dual 否则 dual）
> 成本：**0 采集、2 次训练共 2.5 训练分钟**（GPU dual 74.33s + single 73.13s = 147.46s / 总 150.1s）；今日训练预算 **12.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 数据与模型（M375 真实截图 + M384 扩展 near-target 目标配对：train 21 tasks/28 steps→**479 配对**（near 196、zero 28）；固定留出 6 tasks/10 steps→**173 配对**（near 70、zero 10）；无合成图像）

| 模型 | 参数 | 训练秒 | 训练 loss（ep1→400） | 说明 |
|---|---:|---:|---|---|
| dual-head `PixelPolicyInkscapeV2` | 129,024 | 74.33 | 35.40 → 2.755 | 1000·MSE(x_norm)+CE(31 类 dose) |
| single-head `PixelPolicyInkscapeXOnly` | **127,009** | 73.13 | 31.98 → 0.00002 | 仅 1000·MSE(x_norm)（无 dose 头） |

两者均 seed 0、Adam lr 3e-4 余弦 400 epochs、batch 32、grad clip 5、392×248 RGB + target_x/400、x 目标 x_before/400；预测 dose 均由 x 公式 `clamp(round((target_x−pred_x)/2),−15,15)` 导出。

## 2. 固定 M375 留出集结果（173 配对 / 10 张独立截图 / 6 tasks）

| 指标 | dual-head | single-head |
|---|---:|---:|
| x MAE（SVG 单位） | 1.4858 | **1.3047** |
| x 公式 dose exact | 0.6127 | **0.6243** |
| x 公式 dose hit±1 | 0.8439 | **0.9249** |
| **near_target_exact**（near 70 对） | 0.5000 | 0.5000 |
| zero_true / zero_pred | 10 / 10 | 10 / 10 |
| **no_op_precision** | 0.5000 | 0.5000 |
| no_op_recall | 0.5000 | 0.5000 |

- **偏好判定：`single_head_preferred`**（x MAE −0.1811 更低、near_target_exact 持平 0.5、dose exact +0.0116、hit±1 +0.0810；参数更少 127,009 vs 129,024）。**3c-ok**。
- 对比 v3（旧配对、x MAE 1.7658）：扩展 near-target 目标后两模型 x MAE 均下降（single 1.3047），但 near-target/no-op 仍只 0.5。

## 3. 逐截图/逐 task/距离分桶（防止 173 配对冒充独立泛化）

- **逐截图（10 张）双峰**：single 与 dual 均 **5/10 张 near_exact=1.0、5/10 张 near_exact=0.0**（无中间值）；overall 0.5 是“一半截图全对、一半全错”的掩盖。x MAE 中位：single 1.047（dual 1.097）；最差截图 single t30_s01 **4.735**、t15_s01 2.430、t10_s02 1.884；dual t30_s01 6.376、t10_s02 3.156、t05_s02 2.595。
- **逐 task（single x MAE / dose exact / near_exact / no_op_prec）**：t5 0.776/0.755/0.667/0.667；t10 1.454/0.286/0.0/0.0；t15 2.430/0.235/0.0/0.0；t20 0.257/1.0/1.0/1.0；t25 0.672/1.0/1.0/1.0；t30 2.265/0.588/0.5/0.5（dual 对应 t15 0.046/1.0/1.0/1.0、t20 0.018/1.0/1.0/1.0、t30 3.020/0.588/0.5/0.5、t5 1.446/0.509/0.333/0.333）。
- **距离分桶（single）**：Δx=0（n10）：x MAE 1.338 / exact 0.5 / **no_op_precision 1.0**（zero_pred 5）；1–2（n20）：1.338 / 0.5 / 0.5 / **no_op_precision 0.0**（zero_pred 4）；3–6（n40）：1.338 / 0.5 / 0.5 / **no_op_precision 0.0**（zero_pred 1）；7–16（n41）：1.313 / 0.512；17–32（n41）：1.312 / 0.756；33–48（n21）：1.163 / **exact 1.0**。→ 远距离稳定、near-target 与 near-zero 仍差；Δx=0 的 no-op 精确，但 1–6 区间的预测零动作全部是误判。
- 解释：单头移除冗余分类头后 x 回归与 hit±1 改善，但 38 张独立截图/56 步的视觉泛化上限仍在（逐截图双峰）；需要 3D 增加独立状态/动作后截图数据与后续 3E live 验证，**不宣称 live 成功**。

## 4. 产物与下一步（`M386`：Sprint 3D 动作前后截图闭环转移数据采集；0 训练）

- 产物：`results/computer_use/m385_single_vs_dual_head_ablation.json`；检查点 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt`、`policy_dual_head_m385.pt`。
- M386 预注册草案（1 次采集、0 训练；采集上限已放开）：
  - 30 新 tasks（seed 10；排除 M369/M371/M373/M374/M375 manifests 及 seed4242–4245 全部已有对）；混合小偏移 |Δunits|∈{1,2,3,4} 与大偏移；沿用 M375 协议（等待屏内主窗 ≥900×600、强化前台聚焦、空白点击 + `5`、中心裁剪红域 + 选中校验、oracle ≤8 步 2.0 单位/键、Ctrl+S 解析 `rect@x`）；
  - **每个动作步保存动作前与动作后 392×248 PNG**（`pre_png`/`post_png`），记录 `x_before/x_after/action_dir/action_d/dx_actual`；到达目标后再记录一个 **dose=0 no-op 转移**（前后同状态截图）；
  - 输出 `artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/` + manifest；运行质量门禁（图像完整性、pre/post 配对完整、dx 精确、标签一致、task 隔离、重复 hash、无残留、QGIS canonical）；**collected-ok = ≥27/30 有效 & 所有动作步 dx exact & pre/post 截图配对完整 & resets 30/30 & 无残留 & QGIS canonical**；0 训练。
- 随后 M387（3E）live 闭环验证单独报告，不混入离线成绩；M388 可做状态转移训练/评估。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M385：Sprint 3C 单/双头消融 3c-ok——single-head 127,009 参数 x MAE 1.3047/dose exact 0.624/hit±1 0.925 vs dual 129,024 参数 1.4858/0.613/0.844；near_target_exact 0.5、no_op_precision 0.5（逐截图 5 好 5 坏双峰）；偏好 single_head；0 采集、2 次训练计 2.5 分钟；下一步 M386 Sprint 3D 动作前后截图采集 |
