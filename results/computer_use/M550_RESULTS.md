# M550 结果：H' Phase-1 三应用通用检测修订/联合校准 **550-ok**——忽略贴边连通块后 Scribus/Inkscape/Blender 均 **20/20** 正确（tol=0.004）、distinct-target FPR **1.86–3.17%**（≤5%）；Blender task5 修复；helper 已更新；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 0/600 分钟；采集 3、cap null）　预注册：`M550_PREREG.md`（550-ok = 三应用检测校准表 + 修订检测 3×20/20 & distinct-target FPR≤5% + helper 更新 + 编译/dry-run + check_status_numbers）
> 成本：**0 训练、0 采集、0 推理、0 应用启动**（只读图像统计 + 脚本 helper 更新）。

---

## 1. 三应用校准结果（`experiments/computer_use/m550_detector_calibration.py`；tol=0.004；GIMP 留出未接触）

| 应用 | 基线（最大饱和连通块） | 修订（忽略贴图像边界饱和连通块，若全触边回退） | distinct-target wrong-template FPR（修订） |
|---|---|---|---|
| Scribus v1（M545） | correct 20/20 / diff-FPR 3.17% | **correct 20/20 / diff-FPR 3.17%** | 3.17% ✅ |
| Inkscape v7（M547） | correct 20/20 / diff-FPR 1.86% | **correct 20/20 / diff-FPR 1.86%** | 1.86% ✅ |
| Blender v1（M549） | correct **19/20** / diff-FPR 0.83% | **correct 20/20 / diff-FPR 1.67%** | 1.67% ✅ |

- 修订规则为通用纯像素约束（不含应用/颜色专用逻辑）：涂饱和前景最大连通块若接触图像边界则忽略（全触边时回退全部）；Blender task5 由 19/20 变为 20/20（`c_current=0.3748, c_target=0.3748`）。
- 更新 `experiments/computer_use/m544_phase1_collect_prep.py` `_generic_center` 为修订规则（docstring 记录 M550 依据）；`generic_success` 保持 tol=0.004；`py_compile` 通过、dry-run 4 应用各 20 任务 `prep_ok=true`、task5 `generic_success` 实际返回 `success=True`。
- 产物：`results/computer_use/m550_detector_calibration.json`（基线/修订两检测器在三应用帧上的 correct、all-pairs FPR、distinct-target FPR 表）。
- 判定 **550-ok**：三应用均 20/20 正确且 distinct-target FPR ≤5%，helper 更新 + 编译/dry-run + `check_status_numbers` 通过。

## 2. 边界

- 只读统计/脚本更新；0 训练/0 采集/不启动应用；GIMP 留出零接触；修订规则仅基于截图边界通用约束，适用范围仅当前 392×248 截图/高饱和对象任务外观；单模板 Task A。

## 3. 下一步（`M551`：Phase-1 GIMP v1 采集——留出应用仅评估数据，20 任务 seed60，5 类帧；1 采集会话；0 训练）

- 预注册草案：从 M545/M549 协议适配 GIMP v1（参考 m420/m454：headless GIMP 生成 XCF 红色对象；GUI 打开、检测 red、selection verify 箭头键、headless 解析 x 仅审计）；20 任务 seed60（start 24–196、target 12–216、step 1/key，排除既有对）；每任务采 pre/target_template/stepXX_post/noop_01/undo 帧；**GIMP 为留出应用：仅采集/评估用；不得用于规则/阈值/模型选择（不用 GIMP 调 tol/检测器）**；通用统计用当前固定修订检测器与 tol=0.004（只记录不作为调参依据）；**551-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post 与 pre==undo 有意相同）+ 无坏图 + 无残留 + QGIS canonical ok**；1 次采集会话 ≤30 分钟；0 训练；输出 `results/computer_use/m551_phase1_gimp_collection.json` + `M551_RESULTS.md`。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M550：三应用通用检测修订/联合校准 **550-ok**（忽略贴边连通块：Scribus 20/20 FPR 3.17%、Inkscape 20/20 FPR 1.86%、Blender 20/20 FPR 1.67%（task5 修复）；helper 更新 + 编译/dry-run；0 训练/0 采集/0 推理/不启动应用） |
