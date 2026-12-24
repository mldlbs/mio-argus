# M548 结果：Scribus+Inkscape 跨应用联合校准 **548-ok**——共享 `tol=0.004`：Scribus correct 20/20/FPR 3.68%、Inkscape 20/20/FPR 2.89%（均 ≤5%），helper 默认已更新 0.004；0 训练/0 采集/0 推理/不启动应用

> 日期：2026-12-24（今日训练 0/600 分钟；采集 2、cap null）　预注册：`M548_PREREG.md`（548-ok = 联合表写入 + tol=0.004 通过 + helper 更新 + 编译/dry-run + check_status_numbers）
> 成本：**0 训练、0 采集、0 推理、0 应用启动**（只读图像统计 + 脚本更新）。

---

## 1. 联合校准结果（`experiments/computer_use/m548_joint_calibration.py`；数据：M545 Scribus + M547 Inkscape captured frames；GIMP 留出未接触）

| 应用 | 检查 n | tol=0.002 correct / FPR | tol=0.003 | **tol=0.004（选定）** | tol=0.005 |
|---|---:|---|---|---|---|
| Scribus v1 | 20 | 20/20 / 1.58% | 20/20 / 3.16% | **20/20 / 3.68% ✅** | 20/20 / 4.21% |
| Inkscape v7 | 20 | **17/20** / 1.84% | 18/20 / 2.89% | **20/20 / 2.89% ✅** | 20/20 / 3.68% |
| 合并 | 40 | 0.925 / 1.71% | — | **1.000 / 3.29% ✅** | — |

- 首个同时满足“两应用均 correct 20/20 且 all-pairs wrong-template FPR ≤5%”的共享阈值为 **`tol_norm_width=0.004`**（pooled FPR 3.29%）；`tol=0.002` 对 Inkscape 只有 17/20，不满足。
- 已更新 `experiments/computer_use/m544_phase1_collect_prep.py`：`generic_success` 默认 `tol_norm_width=0.004`，docstring 记录 M548 联合校准依据；编译通过、dry-run `prep_ok=true`（4 应用各 20 任务）、签名确认默认 0.004。
- 产物：`results/computer_use/m548_joint_calibration.json`（两应用阈值表 + pooled 表 + chosen_shared_tol=0.004）。
- 判定 **548-ok**：联合校准表写入、tol=0.004 通过、helper 更新、编译/dry-run、`check_status_numbers` 通过。

## 2. 边界

- 只读统计/脚本更新；0 训练/0 采集/不启动应用；GIMP 留出零接触；Blender 尚未采集，Phase-1 完整共享阈值需在 Blender 采后复核；单模板 Task A。

## 3. 下一步（`M549`：Phase-1 Blender v1 采集——20 任务 seed60，5 类帧；1 采集会话；0 训练）

- 预注册草案：从 M545/M547 采集协议适配 Blender v1（参考 m411/m457：headless 生成 .blend，GUI 打开，检测灰色/品红对象并选区校验、`move_delta` 按键/箭头动作，解析 .blend headless x 仅审计）；20 任务 seed60（start −6..6、target −8..8、step 1/键，排除既有对）；每任务采 pre/target_template（对象置于 target_x 的 .blend 打开截屏）/stepXX_post/noop_01/undo 帧；只像素通用统计（tol=0.004 success/FPR/noop/undo）；**549-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post）+ 无坏图/意外 dup + 无残留 + QGIS canonical ok**；1 次采集会话 ≤30 分钟；0 训练；输出 `results/computer_use/m549_phase1_blender_collection.json` + `M549_RESULTS.md`；GIMP 留出仍零接触。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M548：Scribus+Inkscape 跨应用联合校准 **548-ok**（tol=0.004：Scribus 20/20 FPR 3.68%、Inkscape 20/20 FPR 2.89%、pooled 1.0/3.29%；helper 默认 0.004；编译/dry-run；0 训练/0 采集/0 推理/不启动应用） |
