# M475 预注册（第三任务类型结果收口——报告新增 §6.2.7 旋转（非平移）与边界（M471–M474）；只读文档；0 训练/0 采集）

> 日期：2026-12-23（新预算日：训练 0/600、采集 0、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M471–M474 完成第三任务类型（Blender 旋转）探针 → 数据集 → 策略训练 → live 评测，结果为**部分 learnable / live 7/10 partial**（与平移模板的完美表现形成边界对照），需收口进报告。
> `moves:` 任务族多样性收口：报告补 §6.2.7（M471–M474 旋转第三任务类型：probe/collect/train/live + 部分可学边界 + 假设）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` 新增 §6.2.7（M471 probe-ok R Z 30°/回 0；M472 collected-ok 30/30（attempt1 初始角缺失 fail→attempt2 修复）；M473 rot 策略 v1 离线 x MAE 15.64°/exact 0.5125/hit±1 0.8375/near 0.6333/no_op 0.5/0.5，训练 loss ~7.06 未收敛；M474 live 7/10 partial 18 步，失败 task2 零动作/task3 8 步未收敛/task10 错向 15°；边界：立方体 90° 对称不可观测假设、仅 30 任务/30 步、15° 粗网格、后续可选非对称物体/更细网格 v2）；changelog v2.20；`GOAL_MILESTONES.md` v1.92；`results/computer_use/M475_RESULTS.md`；新日预算重置；**判定 475-ok = 报告更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不启动应用）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **475-ok**：报告 §6.2.7 写入、changelog v2.20、GOAL v1.92、M475_RESULTS 写出、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 live/0 训练/0 采集。
