# M649 预注册（M648 收口 + 扩增数据集核对计划——报告 §6.3.31 + M486 §8 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null；本步 **0 训练、0 采集**，只读文档；墙钟 ≤10 分钟；距 last_run 13 分钟 <20 分钟，按防抖动仅只读工作）
> 背景：M646 Scribus seed63 20/20 valid、M647 Inkscape seed63 20/20 valid、M648 Blender seed63 19/20 valid（task11 target_template `magenta_not_detected`）；seed63 训练域三 app 共 **59 有效任务**（约 +100–120 样本）；GIMP 留出未动；M643 加权损失 seed6 仍因今日 3/3 预算阻塞排队。需收口并定下一步。
> - 只读更新 `M5_REAL_GUI_REPORT.md` §6.3.31（M646–M648 seed63 训练域扩增汇总表：Scribus/Inkscape/Blender valid/步骤/帧/检测器/耗时/verdict；Blender task11 失败与 4 pre==undo 身份帧说明；59 有效任务；GIMP 留出未动）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（记录 seed63 扩增完成；下一步 M650 扩增数据集构建核对：合并旧 387 样本（seed60/61/62 三 app）与 seed63 三 app 采集 JSON（剔除 task11）为 ~500 样本 manifest，硬断言无 gimp，报告 per-app 样本数/位移分布/无重复；0 训练/0 采集 ~2 分钟；之后跨日额度重置 M643 先跑原 387 预注册 seed6 加权损失，再视结果训练 seed7（扩增数据））+ changelog v3.93；GOAL v3.66；`M649_RESULTS.md`；**判定 649-ok = 文档更新 + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' 收口：seed63 训练域三 app 扩增（59 有效任务）文档化 + 下一步 M650 扩增数据集核对（只读文档）。
> `expected_delta:` 报告 §6.3.31 + M486 §8 更新 + changelog v3.93 + GOAL v3.66 + M649_RESULTS.md；check_status_numbers 通过；判定 649-ok；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **649-ok**：文档更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档；0 训练/0 采集；不宣称 H' 或任意界面已解。
