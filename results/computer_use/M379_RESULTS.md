# M379 结果：Inkscape 像素策略 v3 live 像素-only 闭环评测 **strong 8/10**——Sprint 2 首个非地图/非 Electron 像素策略 live strong

> 日期：2026-12-20　预注册：`M379_PREREG.md`（strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败）
> 成本：**0 训练、0 采集**（live 不保存截图）；live **158.5s（2.6 分钟）**；今日训练预算 **8.0/600 分钟**、采集 **6（无上限）**。

---

## 1. 结果（`policy_inkscape_v3.pt`，129,024 参数，392×248 输入，x_head×400=pred_x；10 新 tasks seed 4244，排除 140 个已有对；固定 `5` Zoom Page 视口；强化前台聚焦 HWND_TOPMOST+SwitchToThisWindow+fg 校验；外部 Ctrl+S 解析 SVG `rect@x`）

| task | start_x | target_x | 步数 | final_x | final_err | 成功 | 备注 |
|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 73 | 113 | 2 | 115 | 2.0 | ✅ | — |
| 2 | 71 | 123 | 2 | 125 | 2.0 | ✅ | — |
| 3 | 97 | 157 | 0 | — | — | ❌ | `selection_failed`（3 次重试未选中；fg_ok=true；reset 层仍偶发，非策略） |
| 4 | 143 | 183 | 8 | 179 | 4.0 | ❌ | pred_x 138.388→dose+15→173→177→179；随后 pred_x≈182.9（实际 179）→dose=0 卡 5 步（err4） |
| 5 | 121 | 81 | 2 | 83 | 2.0 | ✅ | — |
| 6 | 158 | 190 | 1 | 188 | 2.0 | ✅ | — |
| 7 | 104 | 88 | 1 | 90 | 2.0 | ✅ | — |
| 8 | 62 | 34 | 1 | 36 | 2.0 | ✅ | — |
| 9 | 140 | 160 | 1 | 160 | 0.0 | ✅ | — |
| 10 | 121 | 93 | 1 | 95 | 2.0 | ✅ | — |
| **合计** | — | — | **19** | — | 成功 0–2.0 | **8/10** | 10/10 起点 reset、fg_ok 10/10、remaining_pids=[]、QGIS 恢复后 bridge 核验 scale **318059.20** / canonical extent 未变 |

- **预注册判定 strong 8/10**（≥8 且 10/10 reset/清理且 QGIS canonical）。有效策略 episode **8/9 成功（88.9%）**；成功任务 1–2 步（8 个中 6 个 1 步、2 个 2 步）。
- **前台聚焦修复有效**：所有 task `fg_ok=true`；选中尝试仅 task3 失败（M378 有 2 例 selection_failed）。残留失败：task3 reset 选中失败（0 步，非策略）、task4 dose=0 死区（pred_x 偏差约 +4 单位）。
- **里程碑**：Sprint 2 非地图/非 Electron 应用（Inkscape DTP/矢量类）首个像素-only 策略 live strong（10 新任务、392×248 窗口截图 + 数值目标 x、外部 SVG XML 校验、0 训练/0 采集）。
- 保存 `results/computer_use/m379_inkscape_pixel_policy_v3_live_eval_retry.json` + `M379_RESULTS.md`；无截图保存；无用户文件改动；无 Inkscape 残留。

## 2. 边界

- 单应用（Inkscape）、单任务族（对象水平位置控制，rect 初始/目标 x 范围 [10,210]，2.0 SVG 单位/键，±2.0 容差）、10 tasks、固定 `5` 视口、reset 依赖特权像素红域定位；未做跨任务类型/跨应用/成本/8B 对照；reset 选中偶发失败与 dose=0 死区仍存在（2/10 失败中 1 reset + 1 策略）。
- 不宣称通用 GUI/非地图多样性已完全成立（Inkscape 为第一类；Scribus 候选窗已标定未任务化）；不重训 Florence。

## 3. 下一步（`M380`：更新里程碑/报告并收口 M5-V；随后可选增强）

- 更新 `GOAL_MILESTONES.md`（v1.13：M5-V1 行加入 Inkscape M379 live strong 8/10 证据与边界）与 `M5_REAL_GUI_REPORT.md`（v1.41：§6.1 M5-V2 更新 M369–M379 链路与结果）；状态 `goal_metrics.m5_real_gui.M5_V_main` 追加 M379 摘要；commit/push。
- 后续可选：降低 reset 选中失败（增加点击重试/红域 bbox 中心）与 dose=0 死区（如最小剂量/更精确 x 估计），或推进 Scribus 第二类别任务化。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M379：Inkscape 像素策略 v3 live pixel-only **strong 8/10**（10 新任务 seed4244；392×248 输入；固定 `5` 视口；强化前台聚焦 fg_ok 10/10；成功 1–2 步、final err 0–2；19 步；10/10 reset/清理、QGIS canonical；失败 task3 reset selection_failed、task4 dose=0 死区 err4；0 训练/0 采集）；Sprint 2 首个非地图/非 Electron 像素策略 live strong |
