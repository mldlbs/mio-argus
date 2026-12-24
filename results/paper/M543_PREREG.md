# M543 预注册（H' Phase-1 基准/采集协议只读设计——统一任务/视觉目标模板/通用反馈/leave-one-app-out/模型与预算/kill criteria；0 训练/0 采集/0 推理）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集、0 推理**，只读设计/文档；墙钟 ≤15 分钟）
> 背景：M541 纠偏（M5-V 冻结为 per-app 工程证据）与 M542 Phase-0 诊断（通用饱和前景检测在既有 191 帧 100% 检出、Spearman ≥0.9996；缺口：无未变化/undo/目标模板帧）。本步只读写出 Phase-1 最小可证伪协议：统一任务族与动作接口、采集流程（pre-action/post-action/no-op/undo/目标模板）、通用成功判定与校准、leave-one-app-out（留出 GIMP v1）+版本留出边界、10⁷–10⁸ 模型与同协议 Qwen3-VL-8B 对照计划、预算与 kill criteria。
> `moves:` 主线纠偏：Phase-1 H' 基准/采集协议只读设计（0 采集、0 训练）。
> `expected_delta:` `results/paper/M543_PREREG.md` + `results/computer_use/M543_RESULTS.md`：Phase-1 协议规格（任务定义/动作接口/输入/通用反馈与成功判定/校准计划/leave-one-app-out/版本留出边界/模型候选与参数量/同协议 8B 与 10¹⁰ 边界/采集与训练预算/kill criteria）；changelog v2.88；GOAL v2.60；state 更新与 next_action M544（只读脚本准备，不执行采集/训练）；**判定 543-ok = 协议/预算/判据写入且 check_status_numbers 通过**；0 训练/0 采集/0 推理。
> `stop_rule:` 只读设计与文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤15 分钟。

## 1. 判定（锁定）
- **543-ok**：Phase-1 协议（任务/动作/输入/反馈/成功判据/校准/划分/模型/预算/kill criteria）+ changelog v2.88 + GOAL v2.60 + M543_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读设计；不采集/不训练/不推理；不宣称任意界面已解决；10¹⁰ 本地不可得保持明确边界。
