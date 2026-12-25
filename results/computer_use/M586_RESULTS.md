# M586 结果：M585 颜色多样性试点收口 + 路线 B 结论 **586-ok**——报告 §6.3.12 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 7 cap null）　预注册：`M586_PREREG.md`（586-ok = 文档更新且 check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.12：M574（387 样本）vs M585（436 样本含 5 色 Inkscape 49）对照表——M574 GIMP 视觉 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55；M585 训练应用 Scribus 0.557/Inkscape 0.507/Blender 0.378 px、5 色 Inkscape 0.40–0.81 px（学会颜色无关定位），但 GIMP 留出退化视觉 3.183 px（max 8.212）/键当量 14.723/≤1 键 0/20/clamp MAE 10.35 且系统性正偏。结论：单应用/单 seed 颜色多样性试点不足且扰动 OOD；M574 仍最佳学习策略；下一步三应用全量颜色/尺寸/背景多样性 + 稳定训练/正则，或预训练骨干（需下载/超参边界），否则记录 H' 负边界；GIMP 零训练/零调参；13.7M 非 10⁸/10¹⁰；不宣称 H'。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M584–M586 路线 B 试点结论/下一步条件。
- `GOAL_MILESTONES.md` v3.04；报告 changelog v3.31；判定 **586-ok**：`check_status_numbers.py` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理。

## 3. 下一步（`M587`：路线 B 第二阶段准备——Scribus 颜色多样性参数化采集脚本 + 色相无关检测器只读验证；0 训练/0 采集/不启动 Scribus）

- 预注册草案：仿 M583 模式，基于 m545/m570_scribus 脚本生成 `experiments/computer_use/m587_scribus_colordiverse_collect.py`（新输出 `m587_scribus_colordiverse_collection.json`、数据目录 `scribus_v1_colordiverse_seed63`、scratch `m587_colordiverse_sla`；SEED=63、20 任务；5 色板同 M583，每任务 `(task-1)%5` 色；Scribus SLA 生成器中 `defineColorRGB('ProbeRed', 211,58,58)` / `setFillColor` 改为任务色；采集窗口检测由 `detect_red`（m403 红专用）替换为色相无关饱和目标检测函数（复刻 m403 逻辑但 mask 为 HSV S>70&V>70，与 M550 一致）；几何/位置/step 协议不变）；只读验证脚本 `m587_scribus_color_diverse_prep.py`：①在既有 Scribus seed60/61/62 全部 PNG 上复算中心 vs 冻结 M550 `generic_center` 要求 max abs diff ≤1e-9、None 一致；②5 色合成色块测试（同 M583）通过；③seed63 20 任务色板/位置 dry-run（每色 4）；输出 `results/computer_use/m587_scribus_color_diverse_prep.json` + `M587_RESULTS.md`；判定 **587-prep-ok = 等价验证 + 5 色合成 + 编译/dry-run + JSON/MD + check_status_numbers 通过**；0 训练/0 采集/不启动应用。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M586：M585 收口 + 路线 B 结论 **586-ok**（报告 §6.3.12 + M486 §8 + GOAL v3.04 + changelog v3.31；只读；0 训练/0 采集） |
