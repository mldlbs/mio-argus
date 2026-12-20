# M386 结果：Sprint 3D 闭环转移数据采集 **partial 24/30**（脚本判定；另 3 个 0 步已在容差内 task）——28 动作步 + 27 no-op 转移 = **55 对 pre/post 392×248 PNG（110 张）**，门禁全过

> 日期：2026-12-20　预注册：`M386_PREREG.md`（collected-ok = ≥27/30 有效且所有动作步 dx exact 且 pre/post 配对完整且每有效 task no-op 对存在且 resets 30/30 且无残留且 QGIS canonical；partial 22–26 且门禁/清理通过；fail <22）
> 成本：**1 次采集会话（collect 6→7；cap null）、0 训练**；墙钟 **402.4s（6.7 分钟）**；今日训练预算 **12.0/600 分钟**。

---

## 1. 结果（30 tasks seed 10，与历史任务对无重复；前 12 个为小偏移 k∈±{1,2,3,4}；固定 `5` 视口 + 强化前台聚焦 + 选中校验；每动作步 pre/post PNG；到达后加 dose=0 no-op 转移）

| 指标 | 结果 |
|---|---|
| 脚本有效轨迹 | **24/30**（partial；22–26 区间） |
| 动作步 / no-op | **28 动作步** + **27 no-op 转移** = **55 对 pre/post**（110 张 392×248 PNG；全部存在、尺寸正确、std>1、损坏 0） |
| pre/post 配对完整 | ✅ true（每个选中 task 的动作步都有 pre/post；每个选中 task 有 noop pre/post） |
| 动作精确性 / 标签 | **all_dx_exact=true**（28/28 步 Δx=±2d 误差≤0.01）；标签公式不匹配 **0**；task 对唯一且与历史无重复 |
| reset / 清理 | resets 30/30；remaining_pids=[]；无 Inkscape 残留 |
| 无效 6 个 task | **task1/2/13**：起点已在容差内（|start−target|=2.0），oracle 0 步、final_err=2.0，因脚本要求 `len(steps)>0` 被判 invalid（但它们有 no-op pre/post 数据；按预注册“终局 |x−target|≤2.0”可视为 0 步有效 → 调整后 27/30）；**task5/6/19**：`selection_failed`（3 次重试未选中，0 步，无 noop） |
| **判定** | 脚本 **partial 24/30**（按 prereg 门禁与清理通过；若 0 步 task 计入有效则 27/30 达阈值；本报告保留脚本判定 partial 并记录规则 bug） |

- **QGIS 环境事件**：采集开始时 `find_qgis_window` 仍按旧硬编码 pid 7508 查找，而实际 QGIS 为重启后的 pid 23908 → `qgis_minimized=False/restored=False`（未最小化 QGIS）；采集结束后外部检查发现 QGIS canvas 为默认世界范围（scale 674,673 / extent [-1.577,-1,1.577,1]），**已通过 bridge `set_extent(CE)` 恢复 canonical（scale 318059.20 / canonical extent 已核验）**。已修复 `m368.find_qgis_window` 改为按窗口标题含 "QGIS" 匹配，避免 pid 失效问题；Inkscape 数据采集未受影响（强化前台聚焦确保 Inkscape 置顶）。
- 数据产物：`artifacts/computer_use/m5v/sprint2_inkscape_closed_loop/manifest.json` + 110 张 PNG（`taskXX_stepYY_pre/post.png`、`taskXX_noop_pre/post.png`）；`results/computer_use/m386_inkscape_closed_loop_collection.json`。
- 独立性：30 任务对、27 个选中 task 的 27 个 no-op 转移 + 28 动作转移；小偏移任务（|Δunits|=1,2,3,4）覆盖 dose=1/2/3/4 的转移（含 2 个已在容差的 0 步 task）。

## 2. 边界

- 采集 partial（3 个 selection_failed + 3 个 0 步容差内 task 被脚本判 invalid）；QGIS 采集期间未最小化、结束后已恢复 canonical；数据门禁通过但尚未用于训练；0 训练；不宣称 3E live 成功。

## 3. 下一步（`M387`：Sprint 3E live 闭环验证——single-head 策略（M385，含 near-target 训练）在 10 新任务 seed 4246；0 训练/0 采集）

- 预注册草案：
  - 策略 `artifacts/computer_use/m5v/sprint2_inkscape_arrow_v4/policy_single_head_m385.pt`（M385 single-head 127,009 参数，x MAE 1.3047，near_target_exact 0.5，no_op_precision 0.5；**3E 单独报告，不与离线成绩混合**）；
  - 10 新 tasks（seed 4246；排除 manifests v1–v4 + seed4242–4245 + M386 seed10 全部任务对）；392×248 输入、固定 `5` 视口、强化前台聚焦、同 dose 公式；≤8 步、±2.0 容差；
  - 记录 live 成功数、步数、final err、near-target/no-op 失败案例（pred_x 偏差、dose=0 死区）、reset/清理/QGIS canonical（若 QGIS 运行中；按标题匹配找到并最小化/恢复）；
  - 判据：**strong ≥8/10 且 10/10 reset/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集（不保存截图）。
- 后续（M388+）：用 M386 的 55 对 pre/post 状态转移数据做状态转移训练/验证（如预测 post x / Δx 或验证 S_t→A_t→S_{t+1}），并修正 0 步任务有效性判定与 QGIS 查找。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M386：Sprint 3D 闭环转移采集 partial 24/30（脚本判定；task1/2/13 0 步已在容差内、task5/6/19 selection_failed）；28 动作步+27 no-op=55 对 pre/post（110 张 392×248 PNG），pre/post 完整、dx exact 100%、标签不匹配 0、resets 30/30、无残留；QGIS 未最小化且结束后已 bridge 恢复 canonical；修复 find_qgis_window 标题匹配；402.4s；1 采集、0 训练；下一步 M387 Sprint 3E live（single-head 策略） |
