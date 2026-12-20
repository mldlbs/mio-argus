# M383 预注册（Sprint 3A 数据引擎审计：数据独立性统计 + 标签一致性 Oracle + 质量门禁 + P0 双头一致性；0 训练/0 采集）

> 日期：2026-12-20（用户 Sprint 3 指导后优先项；今日训练预算 9.5/600 分钟；采集 6、cap null；本步 **0 训练、0 采集**——只读离线审计）
> 背景：用户指出当前最有价值资产是 M369–M382 的真实 GUI 采集与确定性标注链路，并给出 P0（x 回归与 dose 分类重复监督/一致性）、P1（目标配对≠独立视觉状态，需分别报告截图数/配对数/覆盖/类别分布/按 task 泛化）、P2（缺动作后视觉反馈 S_t→A_t→S_{t+1}）与自动化数据质量门禁。本步先离线测量 P0/P1 与现有数据门禁，不改模型/不堆数据。
> `moves:` M5-V 训练数据引擎升级（Sprint 3A）：量化数据独立性、标签一致性与双头一致性，定位 deadzone/边界/饱和错误，建立可复现质量门禁。
> `expected_delta:` 审计对象：`sprint2_inkscape_arrow`（v1/M369）、`_v2`（M373）、`_v3`（M374）、`_v4`（M375）manifests；产出 `results/computer_use/m383_data_engine_audit.json`：
> 1. **数据独立性统计**：每数据集 total/valid tasks、valid steps、独立 PNG 数、PNG sha256 去重数/重复数、目标配对样本数（orig + x_before±{8,16,24,32,48}∈[6,214]）、每截图目标覆盖 min/median/max、target_x 范围；
> 2. **图像完整性**：每 valid step PNG 存在、尺寸（v1 196×124；v2–v4 392×248）、RGB、非黑（std>1）、损坏数；重复 hash 列表；
> 3. **任务隔离**：M375 留出（task%5==0）与训练 task id/任务对无交集；M382 合并池（M374 全屏有效 + M375 非留出）与 M375 留出对无重复；跨数据集重复 (start_x,target_x) 对统计；
> 4. **标签一致性 Oracle**：全部 valid steps 检查 (a) 动作方向/剂量 vs dx_actual=±2d（误差≤0.01）(b) 理论 `clamp(round((target−x_before)/2),−15,15)` 与记录动作一致数/不匹配数 (c) 饱和 |dose|=15 计数、半整数舍入计数、奇偶差检查；(d) 配对目标样本的 signed dose 分布（−15..15 直方图、|dose|≤1 死区占比、饱和占比）；
> 5. **P0 双头一致性（M375 留出 6 tasks/10 steps×配对目标）**：对 `policy_inkscape_v3.pt` 与 `policy_inkscape_v4.pt` 分别计算 xhead 公式 dose vs cls head dose 一致率、xhead dose exact/hit±1、x MAE；按 `|target_x−pred_x|≤1`（deadzone）分组：deadzone 占比、deadzone 内 true_dose≠0 却预测 dose=0 的比例、非 deadzone 误差；按 task 的 x MAE/dose exact 表；
> 6. **自动化质量门禁**：对 v4（M375）与 M382 合并训练池检查 image_integrity / task_isolation / label_consistency / action_truth / duplicate_screenshots；state_transition_ready（动作后截图）当前为 0 → 预期 FAIL 并记为 P2 缺口；总门禁 PASS/FAIL 明细；
> 判据：**audit-ok = 产出 JSON 且 v4 label_consistency 不匹配=0、dx_exact 100%、task_isolation 通过、image_integrity 损坏=0；否则 audit-fail**；0 训练/0 采集；保存 `M383_RESULTS.md`。
> `stop_rule:` 一次离线审计 ≤10 分钟；0 训练、0 采集；仅只读 manifests/PNG 与已有 policy_inkscape_v3/v4 检查点；不改数据/模型；记录实际；不重训 Florence。

## 1. 审计脚本
`experiments/computer_use/m383_data_engine_audit.py`：读 4 个 manifest、PNG sha256、v3/v4 检查点（`PixelPolicyInkscapeV2`，x_norm=400），输出 JSON + 打印摘要；无 GUI 动作。

## 2. 判定（锁定）
- **audit-ok**：JSON 产出且 v4（M375）label_consistency 不匹配=0 且 dx_exact 100% 且 task_isolation 通过 且 image_integrity 损坏=0；
- **audit-fail**：任一不满足；P2 state_transition_ready 缺失单独记录为已知缺口（不作为本次 audit-fail，但门禁标记 FAIL）。

## 3. 边界
- 离线只读审计；0 训练/0 采集；不宣称模型改进；P2 动作后截图数据留待 M384。
