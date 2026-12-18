# M285 结果：fresh QGIS + 双检测第 3 次中断/Esc 重试仍 **fail 3/5** → 按 §5 停止中断路线并记 blocker

> 日期：2026-12-18　预注册：`M285_PREREG.md`（5 稳定任务；5/5 strong、4/5 partial、≤3 fail→第 3 次失败停路线）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **57.9 秒**（计 1.0 训练分钟）；live 脚本 **1.87 分钟（111.9s）**；今日训练预算 **7.8/600 分钟**、采集 **0/2**。

---

## 1. 环境重启与新基线

- 仅终止自有 Untitled Project QGIS pid 30708；用 `PYQGIS_STARTUP=experiments/qgis/qgis_bridge/_startup.py` + `MIO_SEED_SHP=artifacts/qgis_real/bigemap/vector/sjs_admin_20261105.shp` 重启 `D:\QGIS\bin\qgis-ltr.bat`，**8.1s** 后 bridge ping ok，新 pid **10408**；
- 新基线：**base_pool 238 / base_dd 0**（M283 最大化时 290/1 的异常状态已清除）。

## 2. 结果（5 稳定任务；fresh QGIS pid 10408；双检测 visible 100ms cap4s → UIA top-level fallback；注入 1 次外部 Esc）

| Trial | 任务 | Step1/2 安全点击 | 对话框检测（模式/settle） | 外部 Esc 恢复 | restored | 完整成功 |
|---|---|---|---:|---|---:|---:|
| 1 | Project→`Properties…` | `Project` / `Properties…` | visible / 0.51s → `Project Properties — CRS` | ✅ **102.34ms** | True | **True** |
| 2 | Settings→`Custom Projections…` | `Settings` / `Custom Projections…` | visible / 0.91s → `Options — User Defined CRS` | ✅ **103.51ms** | True | **True** |
| 3 | Settings→`Options…` | `Settings` / `Options…` | visible / 0.82s → `Options — User Defined CRS` | ✅ **103.52ms** | True | **True** |
| 4 | Raster→`Raster Calculator…` | `Raster` / `Raster Calculator…`（top1 精确、enabled） | **none** / 4.06s（visible 0 + UIA 0） | 未触发（无 dialog_h） | True | **False** |
| 5 | Project→`Snapping Options…` | `Project` / `Snapping Options…`（top1 精确、enabled） | **none** / 4.06s（visible 0 + UIA 0） | 未触发（无 dialog_h） | True | **False** |

- **预注册判定 fail 3/5**：未达 partial/strong；**第 3 次中断尝试失败**（M281 fail/aborted、M283 fail 3/5、M285 fail 3/5）→ 按 §5 **停止中断路线**并记 blocker。
- 成功完成的 3 个 trial：Esc 后 dialog_h 在 **102.34–103.52ms**（中位 103.51ms）消失、restored、0 fallback/helper/still/错误点击；覆盖参考 **10/10 top1 一致/10/10 目标存在**。
- Trial4/5 失败点：策略 Step1 菜单打开、Step2 精确选中/安全/点击后，visible 轮询 4s + UIA 顶层窗 fallback 均未发现新窗；未触发 Esc；restored=True（无残留）。**fresh QGIS 清除了 base_pool 290/dd1 差异，但失败仍在第 4/5 个连续任务出现**（与 M283 相同）；说明非单纯窗口最大化/会话残留，可能是连续多次模态对话框后交互/检测的累计状态问题，原因未定位；不再重复中断配置。
- 0 采集、未重训 Florence；无输入/保存/写文件；中断试点仅单次 Esc，不测点击中途竞态/多指令/键盘输入。

## 3. 判定与边界

- **成立**：fresh QGIS 基线恢复 238/0；在检出对话框的 3 个连续 trial 上外部 Esc 可 ~103ms 恢复且无残留/错误点击（与 M281/M283 的已检出样本一致）；5/5 restored。
- **不成立**：整体中断恢复 3/5 fail；连续第 4/5 任务对话框 4s 内 visible/UIA 均未检出；按 §5 停止中断路线，记录 blocker；不宣称中断恢复 strong/5-of-5；不外推其他任务/软件；0 采集、未重训 Florence。

## 4. 下一步（`M286`：更新 M5 报告 v1.16 纳入 M285 第 3 次失败与停路线 blocker）

- 将 M285（fresh QGIS pid 10408/base_pool238/dd0；3/5 完整中断 Esc 中位 103.51ms；trial4/5 visible+UIA 4s 均无新窗；restored 5/5、覆盖 10/10；第 3 次失败→按 §5 停止中断路线并记 blocker）追加进 `M5_REAL_GUI_REPORT.md`（v1.16；更新 M5-15/中断路线关闭/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M285：fresh QGIS（pid 10408，base_pool238/dd0）+ 双检测第 3 次中断尝试 fail 3/5（trial1–3 Esc 102.34/103.51/103.52ms 恢复；trial4/5 visible+UIA 4s 无窗；restored 5/5；覆盖 10/10）；按 §5 停止中断路线并记 blocker；下一步 M286 更新 M5 报告 |
