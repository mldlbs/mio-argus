# M335 预注册（blocking-instrument 只读可行性探针）：真实自绘/画布任务 + 机械终局验证 + 分块观察可行性

> 日期：2026-12-19（今日训练预算 4.0/600 分钟；采集 0/2；本步 **0 训练、0 采集**）；live ≤15 分钟；fresh QGIS pid 10408 running
> 背景：2026-12-19 主场景修正（`M5_TRAINING_GOAL_REASSESSMENT.md` v1.1）：主线是自绘/像素真实 GUI（M5-V）；真实自绘 GUI 像素路线受 Florence-2 固定 768/裁剪上限 1.17×<1.4× 阻塞（`M4C_RESOLUTION_CEILING.md`）。本探针只读检查 QGIS 的 `QgsMapCanvas`（真实自绘画布，bridge `canvas`：rect/scale/extent）是否能提供：(a) 无 UIA 可访问名的画布任务目标；(b) 机械终局验证（bridge `truth` 的图层 selected/visible/extent/scale 或 `canvas` 的 extent/scale）；(c) 分块/动态分辨率观察的几何可行性。
> `moves:` M5-V 主线（自绘/像素真实 GUI）：blocking-instrument 可行性探针，寻找真实画布任务 + 终局验证机制 + 分块观察几何可行性，为 M5-V 预注册提供依据。
> `expected_delta:` 只读诊断 JSON/MD：canvas rect/scale/extent、UIA 候选落入画布区域数量、画布截图颜色统计（是否已渲染）、bridge 可用终局验证字段（truth/canvas）、2×2/3×2 分块尺寸与屏幕占比；判定 go-canvas-task-feasible / mixed / no-go；0 训练/0 采集。
> `stop_rule:` 一次只读探针（≤15 分钟）；0 训练/0 采集；不点击/不输入/不保存/不写文件（仅读取 bridge/UIA/屏幕像素统计）；失败一次记录停止；不重训 Florence。

## 1. 协议（fresh QGIS pid 10408；只读）
1. `client.call({"op":"canvas"})` 与 `{"op":"truth"}`：记录 canvas class/rect/scale/extent、图层 visible/selected/features、tool、console_visible；检查 bridge 源码确认可用终局验证字段（canvas extent/scale；truth selected/visible；set_extent 等环境 op 仅作参考）；
2. UIA 树（`M20.find_qgis_window` + `M244.capture_uia`）统计与 canvas rect 相交的具名控件数（中心点在画布内或与画布重叠面积 >50%），列出样例；用于确认画布内容本身无 UIA 可访问名；
3. 屏幕截图只读：`pyautogui.screenshot()` 取 canvas rect 区域，计算亮度均值/标准差/唯一颜色近似数/非背景像素比例，确认画布已渲染且非空白；
4. 分块几何诊断：按 canvas rect 计算 2×2、3×2、4×3 分块每块像素尺寸与占屏比例（不裁剪落盘、不训练）；
5. 输出 JSON 与判定。

## 2. 判定（锁定）
- **go-canvas-task-feasible**：canvas rect 有效（宽高 ≥500 px）且截图像素非空白（std≥5 且非背景比例 >1%）且画布内 UIA 具名控件 ≤2（基本无 UIA 捷径）且 bridge 至少提供 1 个机械终局验证（canvas extent/scale 或 truth selected/visible）→ 进入 M5-V 预注册设计；
- **mixed**：部分条件不足（记录缺口，例如缺少可用验证字段/画布空白）；
- **no-go**：画布无法读取/无渲染/无机械验证 → 换候选（其他自绘应用/Notepad 画布等）并记 blocker。

## 3. 边界
- 只读可行性探针，不点击/不移动地图/不改状态；QGIS pid 10408 单会话；0 训练/0 采集；不宣称 M5-V 成立，只判定是否存在可预注册的真实自绘画布任务与验证器路径。
