# M340 结果：Pinta 标定重试 **partial**（2.5s 等待后基线正常渲染 std 35.52 / 4,951 色；拖拽后 846,311 像素变化但 Ctrl+Z 未恢复，残差 846,320）

> 日期：2026-12-19　预注册：`M340_PREREG.md`（修正时序重试一次；calibration-ok = render std≥5 且 draw changed>100 且 undo 残差≤20 像素/≤5%）
> 成本：**0 训练、0 采集**（~30s）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh Pinta 空文档；focus→等 2.5s→渲染校验（失败 re-focus 再等 1.5s，baseline_retries=1）→拖拽 180px→等 0.8s→Ctrl+Z→等 0.8s）

| 指标 | 值 |
|---|---|
| 窗口 rect / launch | [78, 78, 1150, 800] / 3.5s，baseline_retries=**1**（首次仍黑，第二次等待后渲染） |
| 基线截图 | mean_gray 145.61、**std_gray 35.52**、量化颜色 **4,951** → render_ok=True |
| 绘制 after vs base | mean_abs **97.29**、changed_gt30 **846,311**（~92% 窗口）、中心条带 changed_gt30 132,880 |
| Ctrl+Z undo vs base | mean_abs **97.33**、changed_gt30 **846,320**、中心条带 changed_gt30 132,882 → undo_restored=False |
| 清理 | remaining_pids=[] |
| **预注册判定** | **partial**（render 与 draw_changed 成立、undo 未恢复） |

- **解释边界（不夸大）**：拖拽导致几乎整窗（92%）变化，远大于 180px 线条应有变化，怀疑拖拽触发了 Pinta 首次运行/欢迎层退出或画布布局/缩放整体变化（而非单纯画一条线），Ctrl+Z 也未能回到基线；本次证据不足以区分“画布绘制动作生效”与“界面状态整体切换”。M339（fail，首次全黑）+ M340（partial，撤销不恢复）= Pinta 标定连续 2 次未达 calibration-ok；按 §5 与 M340 stop_rule 改换候选应用（Tiled），不第三次重复同配置。
- 0 训练/0 采集；未保存/未写用户文件；QGIS pid 10408 未触碰；Pinta 已清理无残留。

## 2. 边界

- 仅一次重试，未保存/未验证 PNG/ORA 导出；无法确认拖拽是画线还是欢迎层/布局切换；Pinta 暂列候选（保留 UIA 0 具名优势），待后续用更稳的启动/文档准备协议再评估。

## 3. 下一步（`M341`：切换 Tiled 画布标定——生成最小 TMX 项目并打开）

- 写 M341 预注册：生成最小合法 TMX（如 4×4 网格，1 个小 tileset 内嵌或外部 PNG 由脚本生成到 `artifacts/computer_use/m5v/`），用 `tiled.exe <tmx>` 打开；等待 2.5s 并验证窗口渲染 std≥5；截图统计画布区域；读取 UIA 具名控件（确认画布内容是否可访问）；关闭并终止本次 pid；0 训练/0 采集；若可则 M342 再做画布点击改瓦片 + 保存 TMX 验证。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M340：Pinta 重试 partial（等 2.5s 后渲染 std 35.52/4951 色；拖拽 846,311 像素变化疑整体界面切换；Ctrl+Z 不恢复）；连续 2 次未达 ok → 按计划切 Tiled；0 训练/0 采集 |
