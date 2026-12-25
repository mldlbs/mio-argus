# M591 结果：M590 失败收口 + 路线 B 暂停/边界总结 + 只读健康检查 **591-ok**（591-health-ok）——报告 §6.3.13 + M486 §8 更新；QGIS canonical ok、无残留、unpushed 0、预算一致、证据文件 **367/367**；0 训练/0 采集

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 9 cap null）　预注册：`M591_PREREG.md`（591-ok = 文档更新 + 健康检查 ok + check_status_numbers 通过）
> 成本：**0 训练、0 采集**（只读文档 + 健康检查；QGIS bridge 只读 canvas）。

## 1. 健康检查（`experiments/computer_use/m591_health_check.py` → `results/computer_use/m591_health_check.json`）

| 检查项 | 结果 |
|---|---|
| QGIS canonical（scale 318059.1985124024、extent 匹配、bridge ok） | **ok** |
| 残留应用进程（inkscape/scribus/blender/gimp/pcbnew/freecad/kicad） | **[]** |
| git 同步（origin/master..HEAD） | **unpushed 0** |
| 状态/预算一致（date 今日 2026-12-25、train 85.36/600、collect_cap null） | **ok** |
| 关键证据文件 M454–M590（PREREG/RESULTS 循环 + 关键 JSON + 报告/GOAL） | **367/367 present**（missing []） |
| issues | [] |
| 判定 | **591-health-ok** |

- 注：`git status --porcelain` dirty_lines 90 为既有未提交改动（AGENTS.md、duck_* 等，非本步）；本步仅提交指定 M591 文件。

## 2. 文档收口

- `M5_REAL_GUI_REPORT.md` 新增 §6.3.13：M590 Blender 颜色多样性 live 采集 590-fail（0/20 valid、全部 `selection_failed`、仅 20 target_template PNG；target_template 色块可检测但全窗口色相无关检测疑似 UI 饱和小元素干扰/聚焦问题；1721.0s=28.68 分钟；无残留/QGIS ok）；路线 B 状态：可用颜色多样性数据 Inkscape 49 + Scribus 44（Blender 0；基础 387 → 480 不完整三应用）；M585 单应用试点已致 GIMP 退化；**路线 B 暂停，不重复同配置**；H' Phase-2 当前负边界（最佳学习 M574 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55；手工通用反馈 M565 18/20 非学习）；剩余条件（需新预注册）：①视图裁剪检测器诊断 + 小规模 2 任务 Blender 试采后再决定是否全量；②联网预训练骨干/放宽 >10⁸ 边界（不重用 Florence）；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M590–M591：Blender 失败/路线 B 暂停/边界总结。
- `GOAL_MILESTONES.md` v3.09；报告 changelog v3.36；判定 **591-ok**：`check_status_numbers.py` 通过。

## 3. 下一步（`M592`：blocking-instrument——Blender 颜色多样性检测器视口裁剪诊断 + 小规模 2 任务试采；0 训练；≤8 分钟 live）

- 预注册草案：实现 `experiments/computer_use/m592_blender_color_pilot_diag.py`（基于 m589 脚本改动检测：将 `detect_saturated/wait_saturated` 限制在 Blender 中央视口裁剪区域（如窗口可见区域中央 60%×70%，排除顶部菜单/工具栏/右上 gizmo），并记录每任务等待检测 top-3 组件 area/中心坐标；仅跑 seed63 前 2 个任务（task1 红 #d33a3a、task2 蓝 #3366cc），新 scratch 目录 `m592_diag_blends`/数据仅 `blender_v1_colordiverse_seed63_diag2`，不改 M590 结果/既有数据；成功判据：2 任务 target_template + selection + pre/step/noop/undo 全有效（2/2 valid）→ 证明视口裁剪修复可行、后续再预注册全量 20 任务采集；若仍 0/2 或选择失败 → 记录路线 B Blender 不可行，暂停/关闭路线 B；0 训练；≤8 分钟 live；判定 592-diag-ok = 2 任务执行并 JSON/MD 保存（成功/失败如实），0 训练。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M591：M590 收口 + 路线 B 暂停 + 健康检查 **591-ok / 591-health-ok**（报告 §6.3.13 + M486 §8 + QGIS ok/无残留/unpushed 0/预算一致/证据 367/367；0 训练/0 采集） |
