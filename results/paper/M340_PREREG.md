# M340 预注册（blocking-instrument 现场标定重试一次）：Pinta 空文档画布标定（延长 focus/首帧等待 + 渲染检查）

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟
> 背景：`M339` Pinta 标定 fail（基线/绘制截图全黑 std 0，Ctrl+Z 后 818,257 像素变化，疑首帧/焦点时序；M338 同一 Pinta 渲染正常）。按 §5 同类失败第 2 次尝试，改为更长等待 + 显式渲染校验，不放宽判定。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：重试 Pinta 自绘画布像素绘制→像素验证→撤销恢复标定（修正首帧/焦点时序）。
> `expected_delta:` 启动空文档 → focus 后等 **2.5s** 截基线（若 std_gray<5 则 re-focus 再等 1.5s，最多 2 次；仍黑记 fail 停）→ 画布中心拖 180px 线 → 等 0.8s 截 after → Ctrl+Z → 等 0.8s 截 undo；统计 >30 变化像素；**calibration-ok = 基线 std≥5 且 after 变化 >100 像素且 undo 残差 ≤20 像素（或 ≤5% 绘制像素）；partial = 绘制成功撤销未恢复；fail = 仍全黑/无变化**；0 训练/0 采集。
> `stop_rule:` 仅一次重试（≤10 分钟）；0 训练/0 采集；空 Pinta 文档；不保存/不输入/不登录；关闭仅终止本次启动 pid；若仍全黑或失败即记录停止（不再第三次重复同配置，改 Tiled/窗口抓图路线）；QGIS pid 10408 不触碰；不重训 Florence。

## 1. 协议
同 M339（Popen 空文档 → 新 pid 窗口 ≤15s → focus），但：
- baseline 前等 2.5s 并检查 `std_gray≥5`；若失败 re-focus + 等 1.5s 再检查（最多 2 次）；
- 拖拽 180px 后等 0.8s 截图；Ctrl+Z 后等 0.8s 截图；
- 统计 draw_diff/undo_diff full-window 与中心条带；终止本次 Pinta pid 并核对无残留。

## 2. 判定（锁定，同 M339）
- **calibration-ok**：render std≥5、draw changed_gt30 >100、undo changed_gt30 ≤20（或 ≤5% draw）；
- **partial**：render 与 draw 成立但 undo 残差超阈值；
- **fail**：窗口/渲染仍失败或 draw ≤100。

## 3. 边界
- 仅空文档 1 次拖拽 + Ctrl+Z；不保存/不写用户文件；0 训练/0 采集；不宣称策略/任务成立。
