# M309 结果：`Temporal Controller` 三动作事件轮询序列 3× 重复 **12/12 strong**（72/72 步 checked、restored 12/12、trial_seconds 中位 5.16s）

> 日期：2026-12-18　预注册：`M309_PREREG.md`（2 seq×6=12 trials/72 步；12/12 strong、11/12 partial、≤10 fail；restored<12 中止）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **29.5 秒**（计 0.5 训练分钟）；live 脚本 **1.68 分钟（100.8s）**；今日训练预算 **14.4/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408，base_pool 238/dd0；UIA-only M244 池 + M220 策略 + 100ms checked 轮询 cap2s；2 序×6 trials）

| Sequence | 重复 | 完整成功 | checked 轨迹 |
|---|---:|---:|---|
| 正向 `[T,T,M,M,U,U]` | 6 | **6/6** | Temporal False→True→False；MapTips True→False→True；Unplaced False→True→False |
| 反向 `[U,U,M,M,T,T]` | 6 | **6/6** | Unplaced False→True→False；MapTips True→False→True；Temporal False→True→False |
| **合计** | **12** | **12/12 strong** | **72/72 步 checked 命中预期** |

- **预注册判定 strong**：12/12 完整成功、restored 12/12、recovery_used 全 False、ping 12/12；按 seq 6/6 each；每步 top1 精确，0 错误点击；final symdiff 全 0。
- `trial_seconds`：中位 **5.16s**（均值 5.17；范围 5.09–5.25s，vs M307 5.17s 稳定）；`step_wait_ms` 72 步中位 **58.45ms**（均值 60.61；min 39.22；max 91.26；cap2s 未触达）。
- **像素残差/动画 caveat**：final pd 多数 0.0005–0.1769（trial1 0.0534、trial7/8/10–12 约 0.17），但 **trial9 final pd=13.097**：该 trial Temporal 面板打开时 step5 diff 13.606、关闭 step6 diff 17.7226、结束截图仍有大像素差（checked 已 False、final symdiff 0、UIA 控件集合相同）——疑似 Temporal 面板关闭动画未稳定即截 final 图 / 面板布局残留，**checked 状态主验证恢复 12/12，但不主张像素严格恢复**；记录为边界（后续若需像素判定应等待动画稳定）。
- 0 采集、未重训 Florence；无输入/保存/写文件；fresh QGIS 状态（checked/UIA）恢复基线。

## 2. 边界

- fresh QGIS pid 10408/base_pool238/dd0；2 序列（正向/反向含 Temporal）×6；仅 3 actions（Temporal/MapTips/Unplaced），非任意长序列；以 bridge checked 为主验证；**trial9 final pixel diff 13.097 且 final symdiff 0（可能面板关闭动画/布局残差）**，不主张像素严格恢复；trial_seconds 仍含截图/UIA/esc/focus 等成本（非端到端实时性）；单软件/精确可访问名 caveat 仍在；0 采集、未重训 Florence；中断路线仍停止。

## 3. 下一步（`M310`：更新 M5 报告 v1.28 纳入 M309 3× 复现 strong 与 trial9 像素残差边界）

- 将 M309（12/12 strong、72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.16s [5.09–5.25]、step_wait 58.45ms、final symdiff 全 0、final pd 多数 ≤0.1769 但 trial9 13.097 动画/像素残余边界）追加进 `M5_REAL_GUI_REPORT.md`（v1.28；更新 M5-5/Temporal 三动作稳定性/像素 caveat/复现/索引/变更记录）与 `READER_MAP.md` 第 8 节；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M309：Temporal 三动作事件轮询序列 3× 重复 12/12 strong（72/72 步 checked、restored 12/12、recovery 0、trial_seconds 中位 5.16s [5.09–5.25]、step_wait 58.45ms、final symdiff 0；trial9 final pd 13.097 记录为动画/像素残余边界）；下一步 M310 更新 M5 报告 |
