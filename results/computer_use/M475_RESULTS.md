# M475 结果：第三任务类型结果收口 **475-ok**——报告新增 §6.2.7（M471–M474 旋转：部分可学边界）；只读文档，0 训练/0 采集；新预算日 2026-12-23 重置

> 日期：2026-12-23（新预算日：训练 0/600、采集 0、cap null）　预注册：`M475_PREREG.md`（475-ok = 报告更新且 check_status_numbers 通过）

## 1. 完成内容
- `results/paper/M5_REAL_GUI_REPORT.md` 新增 **§6.2.7 第三任务类型（旋转，非平移）与部分可学边界（M471–M474）**：
  - M471 probe-ok（R Z 30° → rotation_euler.z 0→0.5236→0，28.5s）；
  - M472 collected-ok（attempt1 初始角缺失 fail→attempt2 修复：30/30 任务、30 步/30 唯一 PNG、deg 精确；1 次采集/0 训练，955.8s）；
  - M473 rot 策略 v1 离线：x MAE 15.641°（≈1 键）、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5；训练 loss ~7.06 未收敛；GPU 44.9s；
  - M474 live：7/10 成功（半键=严格口径均 7）、18 步、restored_ok；失败 task2 零动作/task3 8 步未收敛/task10 错向 15°；
  - 边界：立方体 90° 对称不可观测假设（待非对称物体证伪）、仅 30 任务/30 步、15° 粗网格、半键/严格同结果、三任务类型均在 Blender 内。
  - 结论口径：平移模板（x/z）完全可学且单策略多模板 live 20/20 strong；旋转（非平移）仅部分可学 live 7/10 partial。
- `GOAL_MILESTONES.md` v1.92；报告 changelog v2.20；判定 **475-ok**：`check_status_numbers.py` 通过。
- 新预算日 2026-12-23：`budget.date` 重置，train_runs_today=0、train_minutes_today=0、collect_sessions_today=0、collect_cap=null。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集。

## 3. 下一步候选
- 可选：旋转 v2（非对称物体/加标记 + 更细网格 5°）验证对称性假设；或维护/健康检查；或回到主命题（成本/对照表已收口）。
- 注意：旋转 v2 需新采集（1 次采集）+ 训练 + live，且假设未验证前只作为边界改进项。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M475：第三任务类型收口 **475-ok**（报告 §6.2.7 + GOAL v1.92 + changelog v2.20；新预算日重置；只读；0 训练/0 采集） |
