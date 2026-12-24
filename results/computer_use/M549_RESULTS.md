# M549 结果：H' Phase-1 Blender v1 Task A 采集 **partial**——20/20 有效、5 类帧齐全、无坏图/无残留、QGIS canonical ok；dup 23 组=20 有意 noop==final post + 3 有意 pre==undo（可逆恢复）；通用检测 19/20 正确（task5 最大饱和连通块被右侧 UI 元素 792px 抢占 vs 方块 775px）；distinct-target wrong-template FPR 0.83%；953.3s；0 训练/1 采集

> 日期：2026-12-24（今日训练 0/600 分钟；采集 2→3，cap null）　预注册：`M549_PREREG.md`（549-collect-ok = 20/20 有效 + 5 类帧齐全（允许 noop==final post）+ 无坏图/意外 dup + 无残留 + QGIS canonical ok；实际 3 组 pre==undo 意外 dup + 通用检测 19/20 → 按锁定判据 partial）
> 成本：**0 训练**、1 次采集会话（953.3s = 15.89 分钟 ≤30 分钟）。

---

## 1. 采集结果（`experiments/computer_use/m549_phase1_blender_collect.py`；Blender v1 20 任务 seed60 与 m544 dry-run 同生成器；协议参考 m411/m457；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/blender_v1/`，gitignored）

| 指标 | 结果 |
|---|---|
| n_tasks / n_valid | 20 / **20**（reset/selection/success/template ok） |
| n_steps | 20（每任务 1 步，Blender K≤6/目标一格到位） |
| n_pngs / n_unique / 总 dup 组 | 100 / 77 / 23 |
| dup 构成 | **20 组 intentional `noop_01 == final_post`**（同状态对照）+ **3 组 `pre == undo`**（task04/16/20：反向 1 键后精确回到起点 → 可逆性完全恢复，物理预期相同） |
| 其他意外 dup / bad_png / frame_types_ok | 0 / 0 / **True** |
| remaining_pids / QGIS canonical | [] / **ok** |
| 墙钟 | 953.3s（15.89 分钟） |

## 2. 通用像素校准（共享 tol=0.004，M548）

| 指标 | 结果 |
|---|---|
| 最终帧 vs 目标模板中心差（n=20） | 中位 0.0、max **0.585**（仅 task5 离群） |
| tol=0.004 correct | **19/20 = 0.95**（task5 失败：通用检测取最大饱和连通块时，右侧 UI 彩色元素 792px 抢在方块 775px 之前；目标模板中该 UI 仅 472px 所以之前正常） |
| wrong-template FPR（全部 20×19=380 含同目标重复） | 23/380 = 6.05% >5%；其中 **20 对为不同任务但 target_x 相同**（`same-target` 物理上就是正确目标，不应计错误）；**不同 target 的错误对 3/360 = 0.83% ≤5%** |
| noop diff / undo diff 中位 | **0.0** / **0.317**；changed diff 中位 null（全部 1 步任务，无相邻多步 post 对） |

- **判定 partial（按预注册锁定判据）**：20/20 有效、5 类帧齐全、无坏图、无残留、QGIS canonical ok 均满足；但（a）`accidental_dup_groups=3` 实为 `pre==undo` 可逆完全恢复（应归为有意，与 noop==post 同类）；（b）共享 tol=0.004 下通用检测仅 19/20（task5 最大饱和块被右侧 UI 元素抢占；M542 已预警“最大饱和连通块可能被 UI 图标竞争”）；distinct-target wrong FPR 0.83% 正常。
- **通用检测修订方向（不针对 Blender 写专用 parser）**：候选通用规则 = 忽略贴图像边界的饱和连通块（UI 栏/边缘元素通常触边；可动对象不触边）或选择与目标模板最相似的饱和块；需在 Scribus/Inkscape/Blender 三应用帧上联合复核（GIMP 留出零接触），然后更新 helper（M550 只读校准，0 训练/0 采集）。

## 3. 边界

- 1 次 Blender 采集会话（0 训练）；目标模板仅作视觉输入；GIMP 留出未接触；tol=0.004 与通用检测需三应用联合复核；单模板 Task A；Blender 全 1 步任务无多步 changed diff 数据。

## 4. 下一步（`M550`：三应用通用检测修订/联合校准（只读/脚本准备，0 采集/0 训练））

- 预注册草案：只读脚本在 M545 Scribus + M547 Inkscape + M549 Blender 帧上测试通用饱和前景检测修订（忽略贴边界连通块 / 或匹配目标模板颜色块），重算 success tol=0.004、distinct-target all-pairs wrong-template FPR（同 target 重复不计错误）、noop/undo diff 统计；如修正后三应用均 20/20 且 FPR≤5%，更新 m544 `generic_success`/中心检测 helper 默认并记录；如实记录失败；产物 `results/computer_use/m550_detector_calibration.json` + `M550_RESULTS.md`；changelog v2.95；GOAL v2.67；0 训练/0 采集/0 推理/不启动应用；随后 M551 采集 GIMP（留出应用，仅评估数据）。

## 5. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M549：H' Phase-1 Blender Task A 采集 **partial**（20/20 有效、100 PNG/77 唯一、dup23=20 有意 noop==post + 3 有意 pre==undo；5 类帧齐全、无残留、QGIS canonical ok；通用检测 19/20（task5 UI 元素抢占）；distinct-target FPR 0.83%；953.3s；0 训练/1 采集） |
