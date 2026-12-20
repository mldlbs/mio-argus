# M381 预注册（Inkscape 像素策略 v3 live 复现：同策略/协议，10 新任务 seed 4245；0 训练/0 采集）

> 日期：2026-12-20（今日训练预算 8.0/600 分钟；采集 6、cap null；本步 **0 训练、0 采集**——live 不保存截图）；live ≤15 分钟
> 背景：`M379` 首次 live 像素-only **strong 8/10**（10 新任务 seed4244；有效策略 episode 8/9；成功 1–2 步；失败 task3 reset selection_failed、task4 dose=0 死区 err4；10/10 reset/清理、QGIS canonical）。本步不改策略/控制器/协议，仅换 10 个新任务（seed 4245）复现，检验非地图/非 Electron 像素策略 live strong 的稳定性。
> `moves:` M5-V 主场景多样性（Sprint 2）：复现 Inkscape 像素策略 v3 live strong（独立新任务），确认非地图 live 成功不是单次种子/任务侥幸。
> `expected_delta:` `policy_inkscape_v3.pt`（129,024 参数，392×248 输入，x_head×400）；10 新 tasks（seed 4245；排除 M369/M371/M373/M374/M375 manifests 及 M378 seed4243、M379 seed4244 全部任务对）；每 task 新临时 SVG；最小化 QGIS；启动 Inkscape；等待屏内主窗 ≥900×600；强化前台聚焦（HWND_TOPMOST + SetForegroundWindow + ctypes SwitchToThisWindow + 标题栏点击 + `GetForegroundWindow()==hwnd` 校验）；空白点击 + `5` + 等 0.65s；中心裁剪红域（≥15,000）点击选中（第2次尝试 bbox 中心）+ 选中校验 Right1+CtrlS（+2）→ Left1+CtrlS 回起点（每次重试前重新置顶聚焦，最多 3 次）；≤8 步：截窗 visible→392×248 RGB + target_x/400 → 模型 pred_x → `dose=clamp(round((target_x−pred_x)/2),−15,15)` → 方向键 |dose| 次 → Ctrl+S 等 0.9s → 外部解析 SVG `rect@x`（不喂策略）→ |x−target_x|≤2.0 成功停；每 task 清理本次 pid；结束恢复 QGIS 并 bridge 核对 canonical；**strong = ≥8/10 成功且 10/10 起点/选中/清理恢复通过且无残留且 QGIS canonical；partial 6–7/10；fail ≤5/10 或恢复失败**；保存 `M381_RESULTS.md`+JSON；0 训练/0 采集。
> `stop_rule:` 一次 live 评测 ≤15 分钟；0 训练/0 采集；仅 `artifacts/computer_use/m5v/inkscape_scratch/` 临时 SVG 与本次启动 Inkscape pid；评测期间最小化 QGIS 结束恢复并 bridge 核对 canonical；只操作本次 Inkscape 窗口；不保存截图、不碰用户文件/配置/网络；失败记录/中止；不重训 Florence。

## 1. 协议
- 与 M379 完全一致：`policy_inkscape_v3.pt`、392×248 输入、固定 `5` Zoom Page 视口、强化前台聚焦、同 dose 公式（不调参）；仅任务集换 seed 4245。

## 2. 判定（锁定）
- **strong**：≥8/10 成功（终局 |x−target_x|≤2.0 且 ≤8 步）且 10/10 起点/选中/清理恢复通过且无残留 pid 且 QGIS canonical；
- **partial**：6–7/10 成功且恢复通过；
- **fail**：≤5/10 或任一恢复/清理失败。

## 3. 边界
- 单 Inkscape 对象水平位置任务；0 训练/0 采集；不宣称跨应用/成本；不重训 Florence。
