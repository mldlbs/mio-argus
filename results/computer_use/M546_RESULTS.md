# M546 结果：M545 校准接受与 helper 修订 **546-ok**——`generic_success` 默认 tol 改为 **0.002**、注明 no-op 相同帧为有意对照；编译+dry-run prep_ok=true；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 0/600 分钟；采集 1、cap null）　预注册：`M546_PREREG.md`（546-ok = 脚本编译/dry-run 通过 + 文档写入 + check_status_numbers 通过）
> 成本：**0 训练、0 采集、0 推理、0 应用启动**。

---

## 1. 完成内容

- 更新 `experiments/computer_use/m544_phase1_collect_prep.py`：
  - `generic_success(current_png, target_template_png, tol_norm_width=0.002)`（原默认 0.02 → **0.002**）；
  - 顶部 docstring 记录 M546 校准依据与唯一性检查说明：**`noop_01 == final_post` 为有意相同对照帧（同状态无动作），重复检查应排除该对**。
- 编译 `python -m py_compile` 通过；dry-run 4 应用各 20 任务 `prep_ok=true`、`validation_errors=[]`；`inspect.signature` 确认默认 0.002。
- **M545 数据接受**：20/20 任务有效、5 类帧齐全、105 PNG（85 唯一；20 dup 全部为 noop==final post 有意相同）、无坏图/残留、QGIS canonical ok；`tol=0.002` 在 Scribus 数据上 correct 20/20、wrong-template FPR 6/380=1.58% ≤5%（tol=0.02 为 25.26% 不通过）。剩余边界：该阈值仍须在 Inkscape/Blender 采集中再校准；GIMP 留出零接触不得调阈。

## 2. 边界

- 只读/脚本更新+dry-run；不启动应用、不采集、不训练；不改既有结果 JSON；M547 采集 Inkscape 需单独预注册。

## 3. 下一步（`M547`：Phase-1 Inkscape 采集——20 任务 seed60，5 类帧；1 采集会话；0 训练）

- 预注册草案：从 M545 Scribus 采集协议适配 Inkscape v7 的显式全屏/'5' 校准 viewport 协议（参考 m395/m458：fullscreen 可见≥2500×1350、focus、blank click+'5'、red area 校准 [200000,350000]、selection verify Right1(+2.0)/Left1 回、SVG 解析 x）；20 任务 seed60（start 16–196、target 10–210、step 2/key，排除既有对）；每任务采集 pre/target_template（target_x 位置 SVG 打开截图）/stepXX_post/noop_01/undo 帧；manifest+通用像素校准（tol=0.002 success/FPR/noop diff/undo diff）；**547-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post 有意相同）+ 无残留 + QGIS canonical ok**；1 次采集会话 ≤30 分钟；0 训练；输出 `results/computer_use/m547_phase1_inkscape_collection.json` + `M547_RESULTS.md`。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M546：校准接受与 helper 修订 **546-ok**（generic_success 默认 tol 0.002、noop 相同帧说明；编译+dry-run prep_ok；M545 数据接受；0 训练/0 采集/0 推理/不启动应用） |
