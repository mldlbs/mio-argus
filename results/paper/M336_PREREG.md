# M336 预注册（blocking-instrument 现场标定）：QGIS 画布鼠标滚轮/拖拽 → bridge canvas scale/extent 终局验证与基线恢复

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集、无 M220 refit**）；live ≤10 分钟；fresh QGIS pid 10408 running
> 背景：`M335` 判定 M5-V 真实自绘画布任务 go-canvas-task-feasible（`QgsMapCanvas` 1956×1241、渲染 std 64.46、画布内 UIA 仅 1 状态栏项、bridge `canvas`/`truth` 机械验证）。本步标定像素鼠标动作（画布中心滚轮缩放、拖拽平移）能否稳定改变 bridge 可读的 scale/extent，以及 `set_extent` 能否精确恢复基线，作为 M5-V 任务预注册的动作/验证器接口。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：标定画布像素动作（滚轮/拖拽）→ 机械终局验证（bridge scale/extent）→ `set_extent` 恢复，为 M5-V 任务/训练预注册提供可验证动作接口。
> `expected_delta:` 记录基线/滚轮后/恢复后/拖拽后/再恢复后的 scale 与 extent（中心/跨度）、画布区域像素 mean_abs diff；判定 wheel 改变 scale（≥1.1× 或 ≤0.91×）、drag 平移 extent 中心（≥1% 跨度）且 scale 基本不变（±1%）、`set_extent` 两次恢复均在容差内（scale 相对差 ≤0.1%、extent 各分量差 ≤0.005°）；输出 calibration-ok / partial / fail；0 训练/0 采集。
> `stop_rule:` 一次预注册现场标定（≤10 分钟）；0 训练/0 采集；仅画布中心滚轮/拖拽与 bridge set_extent 恢复，不点击 UI 控件/不输入/不保存/不写文件；若 QGIS 画布不可用或恢复失败一次则记录并停止；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；屏幕坐标 canvas rect）
1. `call({"op":"canvas"})` 读基线 scale/extent；聚焦 QGIS 主窗；
2. **wheel**：鼠标移到画布中心 (cx, cy)，`pyautogui.scroll(+2)`（或 +3 若需；按协议固定 +2），等 0.6s，读 `canvas` 新 scale/extent 与截图统计；然后 `call({"op":"set_extent","box": base_extent})`，等 0.5s，读恢复后 scale/extent；
3. **drag**：鼠标在画布中心按下，拖到 (cx+100, cy)，抬起，等 0.6s，读 scale/extent；然后 `set_extent` 恢复并读最终 scale/extent；
4. 记录每步 scale、extent（及中心/跨度）、像素差（canvas 区域 vs 基线）。

## 2. 判定（锁定）
- **calibration-ok**：wheel 缩放因子 ≥1.10（或 ≤0.90）、drag 使 extent 中心位移 ≥1% extent 跨度且 scale 变化 ≤1%、两次 `set_extent` 恢复 scale 相对差 ≤0.1% 且 extent 各分量差 ≤0.005°；
- **partial**：部分条件达成（记录具体缺口）；
- **fail**：画布不可用/动作无效果/恢复失败（记 blocker）。

## 3. 边界
- 仅画布级像素动作标定，不含策略/训练；不点击 QGIS 工具栏（无 UIA 动作捷径）；仅 QGIS pid 10408 单会话；0 训练/0 采集；恢复仅用 bridge `set_extent` 作为测试基座，不主张其为策略动作。
