# M390 预注册（Sprint 3E live 复测：M389 single-head v6 策略，10 新任务 seed 4247；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 14.8/600 分钟；采集 7、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：M389 v6（联合 M375 扩展 near-target 配对 + M386 闭环 pre/post 图像 1274 对训练）固定 M375 留出 x MAE **0.4061**、dose exact 0.9249、hit±1 1.0、near_target_exact **0.90**、no_op_precision/recall **0.90**（v5 1.3047/0.5）；adopted_v6=True。本步在 10 个全新任务（seed 4247）做 live 像素-only 闭环验证，结果单独报告。
> `moves:` M5-V 主场景多样性 Sprint 3E：验证 v6 single-head 策略 live 闭环（目标：在 near-target/no-op 覆盖改善后减少 dose 死区并复现 strong）。
> `expected_delta:` 策略 `policy_single_head_v6_m389.pt`（`PixelPolicyInkscapeXOnly` 127,009 参数，x_norm=400；需 M389 JSON verdict 3d-ok 且 adopted_v6=True 否则退出）；10 新 tasks（seed 4247；排除 manifests v1–v4 + M386 closed-loop + seed4242–4246 全部已有对）；每 task 新临时 SVG；最小化 QGIS（按标题匹配）→ 启动 Inkscape → 等待屏内主窗 ≥900×600 → 强化前台聚焦（HWND_TOPMOST+SwitchToThisWindow+fg 校验）→ 空白点击 + `5` + 等 0.65s → 中心裁剪红域（≥15,000）点击选中（第2次尝试 bbox 中心）+ 选中校验 Right1+CtrlS(+2)/Left1+CtrlS(回起点)（最多 3 次）→ 鼠标移开；≤8 步：截窗→392×248 RGB + target_x/400 → 单头 pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 0.9s → 外部解析 SVG `rect@x` → |x−target_x|≤2.0 成功停；每 task 清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；记录每步 pred_x/action_dose/x_before/x_after/step_err 与失败分类；**strong ≥8/10 成功且 10/10 reset/清理通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M390_RESULTS.md`+JSON。
> `stop_rule:` 一次 live ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；10 tasks seed4247；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
