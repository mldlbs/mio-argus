# M337 预注册（blocking-instrument 现场标定）：QGIS 画布滚轮剂量-响应（`scroll(+10)` / `scroll(+30)`）与 `set_extent` 恢复

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤10 分钟；fresh QGIS pid 10408 running
> 背景：`M336` 显示画布中心 `scroll(+2)` 仅缩放 1.67%（未达 10%），拖拽 +100px 平移 5.12% 跨度且 scale 不变，`set_extent` 两次精确恢复基线。本步标定滚轮剂量-响应，确定可用缩放区间/上限，为 M5-V 画布任务的动作接口定型。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：画布滚轮缩放剂量-响应标定（+10 / +30），确认可达到的缩放幅度与终局 scale/extent 可读性、恢复精度。
> `expected_delta:` 记录 +10、+30 的 scale factor/zoom factor、extent span、中心、像素差 vs 基线、每次 `set_extent` 恢复误差；**usable-zoom-range = +30 产生 ≥10% scale 变化（factor ≤0.909 或 ≥1.10）且两次恢复精确（scale rel ≤0.1%、extent max diff ≤0.005°）；partial = 有单调剂量响应但 +30 <10%；fail = 无响应或恢复失败**；0 训练/0 采集。
> `stop_rule:` 一次预注册现场标定（≤10 分钟）；0 训练/0 采集；仅画布中心 `pyautogui.scroll(+10)`、`scroll(+30)` 与 bridge `set_extent` 恢复；不点击 UI 控件/不输入/不写文件；画布不可用或恢复失败一次记录停止；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；canvas rect 1956×1241）
1. 读基线 canvas（scale/extent/center/span）+ 画布区域截图；
2. 对 dose ∈ {+10, +30}：确保当前=基线（否则 `set_extent` 恢复并核对）→ 鼠标移到画布中心 → `pyautogui.scroll(dose)` → 等 0.7s → 读 `canvas` scale/extent、截图算 pxdiff → `set_extent` 回基线 → 等 0.6s → 读恢复 scale/extent 并算误差；
3. 记录剂量→缩放曲线与恢复检查。

## 2. 判定（锁定）
- **usable-zoom-range**：`scroll(+30)` 使 scale factor ≤0.909 或 ≥1.10（≥10% 缩放）且两次 `set_extent` 恢复均 scale 相对差 ≤0.1%、extent 各分量差 ≤0.005°；
- **partial**：存在单调剂量-缩放响应（+10 与 +30 变化方向一致且 +30 幅度 ≥ +10）但 +30 仍 <10%，恢复可接受；
- **fail**：无剂量响应/方向混乱/恢复失败（记 blocker，换路线）。

## 3. 边界
- 仅滚轮剂量标定（不测键盘/工具栏），不训练策略；0 训练/0 采集；`set_extent` 仅作恢复基座。
