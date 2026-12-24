# M544 预注册（H' Phase-1 采集脚本准备——只读写脚本/编译/dry-run 任务生成；不启动应用/不采集/不训练）

> 日期：2026-12-24（今日训练 0/600 分钟；采集 0、cap null；本步 **0 训练、0 采集、0 推理**，只读脚本准备 + dry-run；墙钟 ≤15 分钟）
> 背景：M543 已定义 Phase-1 协议（Task A：current screenshot + target template；统一 left/right；通用成功判定/校准；leave-one-app-out GIMP）。本步只写 `experiments/computer_use/m544_phase1_collect_prep.py`：统一采集帧计划（pre、target_template、post-action per step、no-op 对照、undo 帧）、只像素通用评估 helper（不调用每应用 headless oracle）、4 应用 20 任务 dry-run 生成（seed 60，GIMP 标记 holdout），**不实现/不执行应用启动**（M545 采集执行前再单独预注册/确认）；编译 + dry-run 检查通过。
> `moves:` 主线纠偏：Phase-1 采集脚本准备（只读写脚本/dry-run，0 采集/0 训练）。
> `expected_delta:` `M544_PREREG.md` + `experiments/computer_use/m544_phase1_collect_prep.py` + `results/computer_use/M544_RESULTS.md`：脚本编译通过、dry-run 4 应用各 20 任务生成（成对边界/范围/唯一性/排除已有对/GIMP holdout 标记）检查通过、帧命名 schema/通用像素 helper 写入；changelog v2.89；GOAL v2.61；state 更新 next_action M545；**判定 544-prep-ok = 编译+dry-run 检查通过且 check_status_numbers 通过**；0 训练/0 采集/0 推理/不启动应用。
> `stop_rule:` 只读脚本编写/编译/dry-run（不启动应用、0 训练、0 采集、不加载模型/不推理）；不改既有结果 JSON；不重训 Florence；≤15 分钟。

## 1. 判定（锁定）
- **544-prep-ok**：脚本编译 + dry-run 任务生成 + 帧计划/schema 检查通过 + M544_RESULTS 写出 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 仅脚本准备与 dry-run；不启动任何应用、不采集、不训练、不推理；M545 执行采集需再预注册并按防抖动/预算执行。
