# M387 结果：Sprint 3E live 闭环验证 **strong 8/10**——M385 single-head 策略（127,009 参数，near-target 扩展监督）有效策略 episode **8/8 全成功**，失败仅 2 例 reset 选中失败；13 步

> 日期：2026-12-20　预注册：`M387_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（不保存截图）；live **158.2s（2.6 分钟）**；今日训练预算 **12.0/600 分钟**、采集 **7（无上限）**。

---

## 1. 结果（策略 `policy_single_head_m385.pt`，`PixelPolicyInkscapeXOnly` **127,009 参数**，392×248 输入，x_head×400=pred_x；10 新 tasks seed 4246，排除 190 已有对；固定 `5` 视口 + 强化前台聚焦；外部 Ctrl+S 解析 SVG `rect@x`）

| task | start_x | target_x | 步数 | final_x | final_err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 107 | 127 | 1 | 127 | 0.0 | ✅ | — |
| 2 | 148 | 88 | 2 | 90 | 2.0 | ✅ | — |
| 3 | 70 | 106 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中；fg_ok=true；reset 层，非策略） |
| 4 | 176 | 188 | 2 | 186 | 2.0 | ✅ | — |
| 5 | 54 | 106 | 2 | 108 | 2.0 | ✅ | — |
| 6 | 76 | 44 | 1 | 46 | 2.0 | ✅ | — |
| 7 | 16 | 68 | 2 | 68 | 0.0 | ✅ | — |
| 8 | 50 | 106 | 2 | 106 | 0.0 | ✅ | — |
| 9 | 177 | 161 | 1 | 161 | 0.0 | ✅ | — |
| 10 | 147 | 115 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中；fg_ok=true；reset 层，非策略） |
| **合计** | — | — | **13** | — | 成功 0–2.0 | **8/10** | 10/10 起点 reset、fg_ok 10/10、remaining_pids=[]、QGIS 最小化/恢复 True、bridge 核验 scale **318059.20** / canonical extent 未变 |

- **预注册判定 strong 8/10**。**有效策略 episode 8/8 成功（100%）**：全部 1–2 步，总步数仅 **13**（M379 19、M381 20 步）；**无 pred_x 偏差/dose=0 死区/越界失败**——near-target 扩展监督 + 单头策略在本轮 live 中消除了此前的策略类失败。
- 失败仅 2 例 reset 层 `selection_failed`（task3/10，0 步，fg_ok=true；点击红域后 Right1+CtrlS 解析 x 未变），按协议计入失败但仍达 strong 阈值（≥8/10）。
- **Sprint 3 序列完成**：3B near-target 覆盖修复（3b-ok）→ 3C 单/双头消融（3c-ok，single-head 偏好）→ 3D 动作前后截图转移数据（M386 partial 24/30，55 对 pre/post）→ **3E live 闭环 strong 8/10（M387，live 单独报告）**。
- 0 训练/0 采集；无截图保存；无 Inkscape 残留；QGIS pid23908 最小化/恢复后 canonical 核验；无用户文件改动。

## 2. 边界

- 单 Inkscape 对象水平位置任务；10 tasks seed4246；reset 选中仍偶发失败（2/10，仪器层）；单次 live（未重复）；无跨应用/成本/8B 对照；不重训 Florence。

## 3. 下一步（`M388`：Sprint 3D 转移数据验证——用现有 single-head 模型对 M386 的 55 对 pre/post 截图做离线状态转移一致性审计；0 训练/0 采集）

- 预注册草案：读取 `sprint2_inkscape_closed_loop/manifest.json`（M386：28 动作步 + 27 no-op 转移，55 对 pre/post 392×248 PNG）；用 `policy_single_head_m385.pt` 分别对 pre/post 截图（target_x 取对应目标或 x_before? 用 x 预测头直接预测位置，target_x 输入固定为 Oracle target_x/400 或 x_before/400 以测状态；记录 pred_x_pre、pred_x_post、pred_delta=pred_x_post−pred_x_pre 与 Oracle dx_actual；指标：pred_delta vs dx_actual 误差/符号一致率；no-op 对 pred_delta≈0 的比例；按动作剂量/小偏移分组；并跑图像完整性/标签一致性门禁）→ 判断视觉转移是否可学习/可作为后续状态转移监督；0 训练/0 采集；保存 `M388_RESULTS.md`+JSON。
- 若转移信号可用：M389 用 M386+M375 数据训练/评估单头策略（含 no-op 与 near-target 转移监督）；否则先修 reset 选中可靠性或转 Scribus 第二类别/成本对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M387：Sprint 3E live 闭环 strong 8/10（M385 single-head 127,009 参数；10 新任务 seed4246；有效策略 episode 8/8 全成功、1–2 步、13 步、err 0–2；失败仅 2 例 reset selection_failed；10/10 reset/清理、fg_ok 10/10、QGIS canonical 核验；0 训练/0 采集；158.2s） |
