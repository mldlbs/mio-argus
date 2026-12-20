# M394 预注册（回退 M390 同几何协议 v6 live 复测 seed 4251；0 训练/0 采集）

> 日期：2026-12-20 准备（防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，**0 训练/0 采集/不运行 live**；下一轮执行）
> 背景：M391–M393 尝试强制全屏/修复聚焦后 live 均 fail（3–5/10）；离线诊断确认训练 M375/M386 与 M390 成功 live 的 392×248 截图实际来自 **996×1250 未最大化小窗默认缩放**（`SW_RESTORE` 还原；red_area 22k–79k；训练 PNG 红 rect bbox ~3:1 拉伸），而真正全屏 + `5` 生效得 red_area 247k–283k（分布失配）。本步不改策略/不重训，回退到 **M390 已验证的采集/评测代码路径**（不强制最大化；同 focus/空白点击/`5` 路径；FAILSAFE=False），在 10 新任务 seed 4250 复测 v6，检验 M390 9/10 可复现。
> `moves:` M5-V 主场景多样性 Sprint 3E：恢复与训练完全一致的观测几何（M390 协议）并复现 v6 live strong。
> `expected_delta:` 策略 `policy_single_head_v6_m389.pt`（127,009 参数，x_norm=400；M389 3d-ok/adopted_v6 校验）；10 新 tasks（seed 4251；排除 manifests v1–v4 + M386 closed-loop + seeds4242–4250 全部已有对；避免复用 M393 seed4250 任务）；每 task 新 SVG；最小化 QGIS（按标题）→ 启动 Inkscape → `find_main_window`（≥900×600）→ M390 同款 focus（SW_RESTORE/topmost/SetForegroundWindow/SwitchToThisWindow/标题栏点击+fg 校验）→ 空白点击（M390 同坐标）+ `5` + 0.65s → safe_rect 更新 `win["rect"]` → 中心裁剪红域≥15,000 + 点击 + 选中校验（Right1+CtrlS +2 / Left1+CtrlS 回起点，最多 3 次）→ ≤8 步：392×248 截图 + target_x/400 → 单头 pred_x → dose 公式 → 方向键 → Ctrl+S → 解析 `rect@x` → |x−target|≤2.0 成功停；每 task 清理 pid；结束恢复 QGIS 并 bridge 核对 canonical；记录 `window_rect`/selection/steps/final_err；**strong ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7；fail ≤5 或恢复失败**；0 训练/0 采集；保存 `M394_RESULTS.md`+JSON。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动 GUI）；执行时一次 live ≤15 分钟，0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；QGIS 最小化/恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 2. 边界
- 单 Inkscape 对象水平位置任务；10 tasks seed4251；0 训练/0 采集；live 单独报告；不宣称跨应用/成本；不重训 Florence。
