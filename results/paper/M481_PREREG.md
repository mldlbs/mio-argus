# M481 预注册（旋转 v2 非对称结果收口——报告新增 §6.2.8 对称性破缺与 live 改善（M477–M480）+ 边界；只读文档；0 训练/0 采集）

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 1、cap null；本步 **0 训练、0 采集**，只读文档更新；墙钟 ≤10 分钟）
> 背景：M477–M480 完成旋转 v2 非对称物体（对称性破缺）链路、数据集、策略与 live 验证：训练 loss 收敛（vs M473 未收敛），live 从 7/10 partial 提升到 9/10 strong；需收口进报告并写清边界。
> `moves:` 任务族多样性收口：报告补 §6.2.8（M477–M480 旋转 v2 非对称：probe/collect/train/live 改善 + 边界）；只读文档。
> `expected_delta:` `M5_REAL_GUI_REPORT.md` 新增 §6.2.8（M477 probe-ok ProbeCube+双蓝子标记；M478 collected-ok 30/30 hide_select 标记一次选中；M479 离线 loss 收敛 0.00003 vs M473 7.06，x MAE 11.4045°、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667；M480 live 9/10 strong 21 步 vs M474 7/10 partial，失败 task10 8 步 err 150°；边界：剩余 1/10 失败、离线 exact 0.70 受 30 截图/15° 网格限制、均 Blender 内）；changelog v2.26；`GOAL_MILESTONES.md` v1.98；`results/computer_use/M481_RESULTS.md`；**判定 481-ok = 报告更新且 check_status_numbers 通过**；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不启动应用）；不改既有结果 JSON；不重训 Florence；≤10 分钟。

## 1. 判定（锁定）
- **481-ok**：报告 §6.2.8 写入、changelog v2.26、GOAL v1.98、M481_RESULTS 写出、check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档收口；0 live/0 训练/0 采集。
