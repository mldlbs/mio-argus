# M335 结果（blocking-instrument 只读探针）：QGIS `QgsMapCanvas` 真实自绘画布任务可行性 **go-canvas-task-feasible**

> 日期：2026-12-19　预注册：`M335_PREREG.md`（只读；0 训练/0 采集；判定 go / mixed / no-go）
> 成本：**0 训练、0 采集**（纯只读探针 ~1 分钟）；今日训练预算 **4.0/600 分钟**、采集 **0/2**。

---

## 1. 结果（fresh QGIS pid 10408；只读，无点击/无输入/无写文件）

| 项 | 值 |
|---|---|
| 画布类 / rect | `QgsMapCanvas`，**1956×1241** @ (300,123)（屏幕 2560×1440） |
| 当前 scale / extent | 318,059.20；[115.123, 39.401, 117.802, 41.100] |
| `truth` 图层 | `provinces` visible=True、features=2、selected=0；tool=`Pan Map`、console_visible=False |
| 画布截图统计（只读） | mean_gray 146.17、std_gray **64.46**、量化唯一色 6,325、top color share 0.1619（非背景 **83.81%**）→ 已渲染、内容丰富 |
| 画布内 UIA 具名控件 | 171 个总候选中仅 **1** 个与画布重叠（`1:500` ListItem/状态栏），没有画布控件可访问名捷径 |
| 桥可用机械终局验证字段 | `canvas`: rect/scale/extent/class；`truth`: scale/extent/tool + layers（name/visible/features/selected/extent/crs/renderer）；另有 `set_extent`/`act`/`layer_tree_click`/`shot` 等只读/动作/恢复 op |
| 分块几何 | 2×2：978×620.5（各占画布 25%，屏幕 16.46%）；3×2：652×620.5（16.67%，屏幕 10.97%）；4×3：489×413.7（8.33%，屏幕 5.49%） |

- **判定 go-canvas-task-feasible**：canvas_valid=True、non_uniform_rendered=True、low_uia_in_canvas=True、has_mechanical_verifier=True（预注册四条件全部满足）。
- **候选真实自绘画布任务族（待 M336 标定后预注册）**：
  1. **画布导航任务**：仅用画布鼠标滚轮/拖拽（像素预测落点，不用 UIA 工具按钮）把地图缩放到目标 scale/中心或到达目标 extent 范围；终局由 bridge `canvas`.scale/extent 机械判定；
  2. **画布要素点击任务**：点击渲染多边形/要素（像素定位），终局由 `truth`.layers[].selected/selectedFeatureCount 机械判定。
- **分辨率/分块可行性初判**：画布 1956×1241 全幅 > Florence-2 真实 GUI 裁剪上限（1.17×<1.4×，`M4C_RESOLUTION_CEILING.md`）；但 2×2/3×2 分块把每块降到 978×621 / 652×621（占屏 16.5%/11.0%），且终局验证不依赖像素，分块/粗到细的观察路线在几何上可行（是否达到可学习/可执行需 M5-V 预注册实验验证，本步不宣称）。
- 0 训练/0 采集；QGIS 状态未变（无点击/输入）。

## 2. 边界

- 只读探针，只证明存在真实自绘画布任务 + 机械终局验证 + 分块几何可行；未执行任何画布交互，未训练/评估视觉策略，不宣称 M5-V 主场景已成立；单会话 QGIS pid 10408；0 训练/0 采集。

## 3. 下一步（`M336`：画布交互与终局验证标定，blocking-instrument 现场小实验）

- 写 M336 预注册并标定：在 QGIS pid 10408 画布中心滚轮缩放/拖拽平移后读取 bridge `canvas` scale/extent 变化，再用 `set_extent` 恢复基线并核对恢复；确认像素观察下动作→终局 verifier 的单调/可恢复关系，为 M5-V 任务预注册提供动作/验证器参数；0 采集/0 策略训练（无 M220 refit）；随后 M337 才写 M5-V 主任务预注册（分块像素策略 + 终局验证）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-19 | v1.0 | M335：QGIS QgsMapCanvas 真实自绘画布只读探针 go-canvas-task-feasible（1956×1241、已渲染 std 64.46、画布内 UIA 仅 1 个状态栏项、bridge canvas/truth 提供 scale/extent/selected 机械验证；分块 2×2=978×621 可行）；0 训练/0 采集；下一步 M336 画布交互/验证器标定 |
