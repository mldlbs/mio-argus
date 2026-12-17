# M279 结果：统一协议覆盖 **9 个安全 QGIS 任务（原 5 + 新 4）** **9/9 strong**；任务墙钟中位 **7.12s**、覆盖 27/27

> 日期：2026-12-18　预注册：`M279_PREREG.md`（9 tasks；9/9 + task_seconds 中位 <9.0s = strong；9.0–10.1s partial；≥10.1s fail）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **59.7 秒**（计 1.0 训练分钟）；live 脚本 **2.3 分钟**；今日训练预算 **5.1/600 分钟**、采集 **0/2**。

---

## 1. 结果（9 安全任务单次；QGIS 3.44.15 pid 30708；同一 handler：step1/2 无 bridge UIA MenuItem；step3 本地化关闭发现 `{取消,关闭}` 优先取消；事件轮询 100ms cap4s/2s）

| 任务 | 关闭按钮（发现 → 选） | settle_wait | task_seconds | 恢复 | 完整成功 |
|---|---|---:|---:|---|---:|
| Project→`Properties…` | `取消` | 0.61s | 7.73s | ✅ | **True** |
| Settings→`Custom Projections…` | `取消` | 0.81s | 7.80s | ✅ | **True** |
| Settings→`Interface Customization…` | `取消` | 0.0s | 7.07s | ✅ | **True** |
| Settings→`Options…` | `取消` | 0.82s | 7.90s | ✅ | **True** |
| Raster→`Raster Calculator…` | `取消` | 0.0s | 7.12s | ✅ | **True** |
| Project→`Snapping Options…` | `关闭` | 0.0s | 6.95s | ✅ | **True** |
| Settings→`Keyboard Shortcuts…` | `关闭` | 0.0s | 7.15s | ✅ | **True** |
| Processing→`History…` | `关闭` | 0.0s | 7.04s | ✅ | **True** |
| Layer→`Embed Layers and Groups…` | `取消`（优先） | 0.0s | 7.05s | ✅ | **True** |

- **预注册判定 strong**：9/9 完整成功 + 恢复 9/9 + `task_seconds` 中位 **7.12s < 9.0s**；0 fallback、0 错误点击、helper 空、still_before/after 空、覆盖参考 **27/27 top1 & target**。
- `task_seconds`：中位 **7.12s**（均值 7.31；p25–p75 7.05–7.73；min–max 6.95–7.90）；`settle_wait_s` 中位 0.0s（均值 0.25，p75 0.61，max 0.82s）；`close_wait_s` 全 0.0s。
- 诊断：27 步活跃中位 **30.74ms**（obs 29.70 + score 1.13；按步骤 28.88/40.42/24.85）= 83.20× vs screenshot-only、2,731.1× vs teacher；**仅诊断，不作为判定/1/100 主张**（本次 run 观测略慢，系列 1/100 未稳定复现不变）。
- `task_seconds` 仍含菜单展开 0.75s、参考观测、esc_fast cleanup；非端到端实时性主张。

## 2. 边界

- 9 个 QGIS 安全任务单次运行（原 5 + 新 4；排除 Plugins `Fetching repositories` 瞬态）；只统一组合既有观测/本地化关闭发现/事件轮询，不改变策略/训练/live 标签；仅打开菜单→对话框→关闭（不改状态/不保存/不输入）；活跃步 30.74ms 仅诊断、不与 task_seconds 混用；输入不对称/单软件 caveat 仍在；0 采集、未重训 Florence。

## 3. 下一步（`M280`：更新 M5 报告 v1.13 纳入 M279 统一 9 任务结果）

- 将 M279（统一协议 9/9 strong、覆盖 27/27、task_seconds 中位 7.12s、settle 0.0s/close 0.0s、0 fallback/helper；活跃 30.74ms 仅诊断）追加进 `M5_REAL_GUI_REPORT.md`（v1.13；扩展 M5-14/统一协议/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；保持全部 caveats；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M279：统一协议 9 任务（原 5 + 新 4）9/9 strong、恢复 9/9、覆盖 27/27、0 fallback/helper；task_seconds 中位 7.12s（min-max 6.95–7.90）；settle 0.0s/close 0.0s；活跃 30.74ms 仅诊断（83.20×）；下一步 M280 更新 M5 报告 |
