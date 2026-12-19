# M367 结果：Sprint 2 Inkscape 像素点击→方向键 nudge→SVG `rect@x` 外部校验 **calibration-ok**（x 40→60→40，Δ20，回基线误差 0）

> 日期：2026-12-20　预注册：`M367_PREREG.md`（calibration-ok = 红 rect 可定位且 |Δx|≥0.5 且反向回基线 ±0.01 且 SVG 可解析且无残留 pid）
> 成本：**0 训练、0 采集**；live ~25s；今日训练预算 **5.0/600 分钟**、采集 **2/2**。

---

## 1. 结果（Inkscape pid 19648 打开 `m367_work.svg`（m365_probe.svg 副本）；测试期间最小化 QGIS pid 7508 后恢复；红 rect id=`probe_rect` 基线 x=40）

| 步骤 | 动作 | SVG size | rect@x |
|---|---|---:|---:|
| baseline | 解析副本 | 351 B | **40.0** |
| 点击红 rect 选中 → Right ×10 → Ctrl+S | 像素点击 + 方向键 | 1307 B | **60.0**（Δx **+20.0**，2.0/键） |
| Left ×10 → Ctrl+S | 反向方向键 | 1307 B | **40.0**（回基线误差 **0.0**） |

- **判定 calibration-ok**：红 rect bbox 像素定位成功（316,274 红像素，质心点击 [970,599] 选中 rect）；SVG 被 Inkscape 写回（351→1307 B，含完整 attrs）；10 次方向键确定 Δx=20.0（2.0 SVG 单位/键）；反向 10 次回基线误差 0.0；base `m365_probe.svg` 未修改；仅终止本次 pid 19648+13204，remaining=[]；QGIS 恢复后 bridge `canvas` 核对 scale 318059.20 / canonical extent 未变。
- **过程记录**：前两次尝试红像素仅 77/301 → 定位失败；查明前台被 QGIS 模态对话框 `Choose a QGIS project file` 占用（已用 WM_CLOSE 安全关闭，QGIS canvas canonical 未受影响）；修复为测试期间 `ShowWindow(SW_MINIMIZE)` 最小化 QGIS + Inkscape 窗口 `HWND_TOP`/标题栏聚焦，结束后恢复 QGIS。**M365 筛图可能受该覆盖影响**，本步渲染 mean 166.77 / std 82.46 / 3511 色为真实 Inkscape 屏幕终局证据。
- 注：红色阈值 bbox 覆盖了 UI 其他红色元素（316k 像素，bbox 较宽），质心仍命中 rect；后续任务标定改用**最大红色连通域**定位，避免 UI 红色干扰。

## 2. 边界

- 仅单对象单次标定（rect x 方向）；0 训练/0 采集；未宣称像素任务/策略成立；未碰用户文件/配置；不重训 Florence。

## 3. 下一步（`M368`：Inkscape 像素可逆任务标定——点击 rect + 方向键剂量-响应（d=1/3/6/10）+ 反向回基线，最大红色连通域定位；0 训练/0 采集）

- 定义 Sprint 2 候选任务族（非地图/非 Electron，Inkscape 像素-only）：**把 rect 移动到目标 x 位置**——策略仅输入窗口截图（像素）+ 数值目标 x；动作 = 点击选中 rect + Right/Left 方向键剂量 d；终局评测器 Ctrl+S 后读 SVG `rect@x`，|x−target|≤2.0 为成功（单键步长 2.0）。
- M368 预注册草案（blocking-instrument，0 训练/0 采集，≤10 分钟）：
  - 对每个剂量 d∈{1,3,6,10}：生成以 x=40 为起点的临时 SVG（不同文件名/副本，避免相互污染）；启动 Inkscape（测试期间最小化 QGIS，结束恢复并核对 bridge canonical）；用**最大红色连通域（面积≥5000 px）**像素定位点击 rect；按 Right d 次→Ctrl+S→解析 `rect@x`；再按 Left d 次→Ctrl+S→核对回基线；同时记录每键 delta；
  - 判据 **calibration-ok = 4/4 剂量满足 |Δx−2d|≤0.01 且反向回基线 ≤0.01 且最大红域定位成功 4/4 且无残留 pid/QGIS 恢复 canonical**；partial = 3/4；fail ≤2/4 或定位/保存失败；
  - 若 calibration-ok：任务参数字典锁定（2.0 单位/键、容差 ±2.0、目标 x 范围/初始位置）；下一步（次日采集额度重置后或作为新采集会话）采 30 任务轨迹训练像素策略并 live 评测。
- 0 训练/0 采集；不重训 Florence。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-20 | v1.0 | M367：Inkscape 像素点击→方向键→SVG rect@x 链路 calibration-ok（Right×10 x 40→60 Δ20，Left×10 回 40 误差 0；QGIS 模态对话框事件已安全处理并核验 canonical）；0 训练/0 采集；下一步 M368 剂量-响应标定（最大红连通域定位、4 剂量） |
