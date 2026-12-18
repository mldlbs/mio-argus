# M311 结果（blocking-instrument 诊断）：Temporal 面板关闭像素残差为 **animation-timing**（+0.05/0.2s pd≈0.17 → +0.5s 起 ≤0.005）

> 日期：2026-12-18　预注册：`M311_PREREG.md`（2 次开/关；判定 animation-timing / persistent-residual；只读诊断）
> 成本：**0 采集**；确定性 M220 配方 CPU 重训 **30.5 秒**（计 0.5 训练分钟）；live 总计约 1 分钟内；今日训练预算 **14.9/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；2 次 Timing 开/关周期，delay 曲线在 checked 回 False 后计）

| Cycle | open checked/wait/pd_open | close checked/wait | +0.05s | +0.2s | +0.5s | +1.0s | +2.0s | final checked / sym / restored |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | True / 81.47ms / 13.57 | False / 49.39ms | 0.1728 | 0.1715 | **0.0037** | 0.0046 | 0.0051 | False/True/False；sym 0；restored True |
| 2 | True / 61.85ms / 13.57 | False / 47.32ms | 0.1702 | 0.1694 | **0.0015** | 0.0017 | 0.0018 | False/True/False；sym 0；restored True |

- **判定 animation-timing（2/2 cycle）**：checked 已回 False 后 0.05–0.2s 仍有约 0.17 的像素差（面板关闭动画/重绘中），到 **+0.5s 起回落至 0.0015–0.0051**（约 100× 下降），并保持至 2.0s；open 时 pd≈13.57（面板打开本身的大像素变化，确认测量有效），关闭后 pd_vs_open 保持 13.57 说明基线恢复。
- 解释 M309 trial9 final pd 13.097：final 截图在 checked 轮询返回后立即截取（未等 0.5s 重绘完成），恰好截到面板关闭过渡帧；**不是持续布局/状态残余**。checked/symdiff 恢复仍为主验证；M5 报告的像素 caveat 应改为“checked 立即恢复，像素在关闭动画约 0.5s 后回落（M311 诊断）；不主张瞬时像素严格归零”。
- 0 采集、未重训 Florence；无输入/保存/写文件；QGIS 状态恢复基线（Temporal False、MapTips True、Unplaced False）。

## 2. 边界

- 仅诊断 Temporal Controller 面板开/关，2 周期；fresh QGIS pid 10408；不改项目数据；不重训 Florence；不重复中断路线；0 采集。像素回落的阈值按预注册（≤0.05 且回落 ≥5× 或 ≤0.01）判定，不主张所有 UI 动画同秒级。

## 3. 下一步（`M312`：更新 M5 报告 v1.29 纳入 M311 诊断）

- 将 M311（animation-timing：2 cycles，+0.05/0.2s pd≈0.17 → +0.5s 起 0.0015–0.0051；M309 trial9 13.097 归因为关闭动画过渡帧）更新进 `M5_REAL_GUI_REPORT.md`（v1.29；修订 M5-5/M309 口径/边界 item9/脚本与索引/变更记录）与 `READER_MAP.md`；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-18 | v1.0 | M311：诊断 Temporal 面板关闭像素残差为 animation-timing（+0.05/0.2s pd≈0.17，+0.5s 起 0.0015–0.0051，open pd≈13.57，checked/sym 恢复 2/2）；解释 M309 trial9 13.097 为关闭动画过渡帧；下一步 M312 更新 M5 报告 v1.29 |
