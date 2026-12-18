# M283 结果：5 稳定任务中断/Esc 重试 **fail 3/5**（前 3 任务完整中断恢复 ~101.7ms；Raster Calculator / Snapping Options 4s 未检出对话框；restored 5/5）

> 日期：2026-12-18　预注册：`M283_PREREG.md`（5 trials；5/5 strong、4/5 partial、≤3 fail；restored<5 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **37.8 秒**（计 0.6 训练分钟）；live 脚本 **1.56 分钟（93.3s）**；今日训练预算 **6.8/600 分钟**、采集 **0/2**。

---

## 1. 结果（5 稳定安全任务；QGIS 3.44.15 pid 30708；策略打开菜单/对话框后注入 1 次外部 Esc，不点关闭；100ms 轮询 cap 2s）

| Trial | 任务 | Step1/2 安全点击 | 对话框检测（settle cap 4s） | 外部 Esc 恢复 | restored | 完整成功 |
|---|---|---|---:|---:|---:|---:|
| 1 | Project→`Properties…` | `Project` / `Properties…` | ✅ 0.61s | ✅ **101.70ms** | True | **True** |
| 2 | Settings→`Custom Projections…` | `Settings` / `Custom Projections…` | ✅ 0.71s | ✅ **101.46ms** | True | **True** |
| 3 | Settings→`Options…` | `Settings` / `Options…` | ✅ 0.71s | ✅ **101.84ms** | True | **True** |
| 4 | Raster→`Raster Calculator…` | `Raster` / `Raster Calculator…`（top1 精确、enabled） | ❌ 4.05s 无新窗 | 未触发（无 dialog_h） | True | **False** |
| 5 | Project→`Snapping Options…` | `Project` / `Snapping Options…`（top1 精确、enabled） | ❌ 4.04s 无新窗 | 未触发（无 dialog_h） | True | **False** |

- **预注册判定 fail（3/5）**：未达 partial/strong；完整中断 3/5，恢复/清理 5/5，覆盖参考 **10/10 top1 一致/10/10 目标存在**，0 fallback、0 错误点击、helper/still 全空、cleaned。
- 完整中断的 3 个 trial：1 次外部 Esc 后真实 `dialog_h` 在 **101.46–101.84ms** 内消失（中位 **101.70ms**，轮询 100ms），0 残留、0 错误点击。
- Trial4/5 失败点：策略 Step1 菜单打开、Step2 精确选中/安全/点击（top1 `Raster Calculator…` rect `[349,45,206,25]` center y=57.5；`Snapping Options…` rect `[6,328,307,25]`），但 4s 内无 useful new window、未触发 Esc；`restored=True`（dd_end=1≤base_dd=1、无残留）→ 属**对话框未检出/未打开**而非 Esc 中断失败；可疑环境差异：本轮 QGIS 主窗为最大化（`Untitled Project — QGIS` rect `[0,23,2560,1369]`；base_pool=290/base_dropdown=1，M281/M279 时为 base_pool=240/base_dropdown=0），任务顺序/累计状态或窗口几何可能影响点击/检测；未重复同配置。
- `task_seconds` 7.60/7.68/7.61/10.61/10.70s（失败 trial 含 4s 等待）；Trial3 与 M281 trial3 不同任务（Options 成功；Interface Customization 未包含本轮）。0 采集、未重训 Florence。

## 2. 判定与边界

- **成立**：3 个 trial 中断恢复成功且干净（Esc ~101.7ms、0 fallback/helper/still/错误点击、恢复 5/5、覆盖 10/10）；证明 Esc 中断机制在这些任务上可行。
- **不成立**：整体 3/5 fail；不能宣称 5/5 中断恢复；Trial4/5 对话框未检出，原因未定（可能窗口最大化/会话累计状态/点击检测）；仅测单次 Esc 中断、不测点击中途竞态/多指令/键盘输入；0 采集、未重训 Florence。

## 3. 下一步（`M284`：更新 M5 报告 v1.15 纳入 M283 重试结果与窗口/会话状态边界）

- 将 M283（5 稳定任务重试：3/5 完整中断恢复 Esc 中位 101.7ms、restored 5/5、覆盖 10/10；Raster Calculator/Snapping Options 4s 未检出对话框，非 Esc 失败；QGIS 最大化 base_pool 290/dd1 环境差异记录）追加进 `M5_REAL_GUI_REPORT.md`（v1.15；更新 M5-15/中断边界/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。下一步候选 M285：恢复已知窗口布局（正常窗）后对 5 任务重跑中断，或改用以 UIA 对话框元素检测替代仅 visible_windows，再预注册。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M283：5 稳定任务中断重试 fail 3/5（3 次 Esc ~101.7ms 完整恢复/干净；Raster Calculator 与 Snapping Options 4s 无新窗、restored 5/5、覆盖 10/10、0 fallback/错误点击）；整体不成立 5/5；下一步 M284 更新 M5 报告 |
