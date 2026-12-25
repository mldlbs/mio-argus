# M592 结果：blocking-instrument Blender 视口裁剪检测器诊断 + 2 任务试采 **592-diag-ok**（执行完成）但**失败**——仍 0/2 valid、全部 `selection_failed`；视口裁剪未修复，按预注册关闭 Blender 路线 B；0 训练、189.5s live

> 日期：2026-12-25（今日训练 7 次/85.36 分钟 cap 600；采集 9 cap null；本步 2 任务诊断试采 189.5s=3.16min，0 训练）　预注册：`M592_PREREG.md`（592-diag-ok = 2 任务执行并保存 JSON/MD，成功/失败如实）
> 成本：**0 训练**、2 任务 live 诊断（189.5s = 3.16 分钟）；数据仅 `blender_v1_colordiverse_seed63_diag2`；不改 M590/既有数据/GIMP 留出。

## 1. 结果（`experiments/computer_use/m592_blender_color_pilot_diag.py` → `results/computer_use/m592_blender_color_pilot_diag.json`；检测限制窗口中央裁剪 x/y 15–85%）

| 指标 | 结果 |
|---|---|
| 执行 / valid | 2 / **0**（seed63 task1 红、task2 蓝；均 `selection_failed`） |
| selection 验证 | task1 start 1.0 → x_plus1 1.0 / x_back 1.0（5+5 次尝试）；task2 start −2.0 → −2.0 / −2.0；G X 1/−1 后 blend x 未变（点击未选中 cube） |
| 帧 | 仅 2 张 target_template PNG（area 原 red 37,539 / blue 13,717 全分辨率）；无 pre/step/noop/undo |
| diag_log（26 条） | 裁剪后仍检测到超大饱和连通域：如 task1 初始 area **419,382** bbox 892×735 center (1115.6,553.5)、后续稳定 area **24,812** bbox 1072×735 center (782.2,521.7)；task2 类似；target_template 检测到的对象区域也与这些大区域不一致 |
| 环境 | remaining_pids []、QGIS canonical ok；耗时 189.5s（3.16 分钟） |

- **诊断结论**：裁剪到中央视口后仍会出现 large saturated viewport region（419k/24.8k px），且点击中心与 cube 位置不一致 → selection 失败不是单纯 UI 工具栏干扰，更可能是**渲染色块本身饱和形态/世界背景或点击坐标映射**问题（或 Blender 焦点/拾取）；继续修复需重设计 Blender 材质/背景与检测/点击映射，成本高且 M585 已显示颜色多样性试点对 GIMP 无益反损。
- 按预注册失败分支：**记录 Blender 颜色多样性不可行，暂停/关闭路线 B**；不再重复 Blender 采集配置。当前颜色多样性可用数据仅 Inkscape 49 + Scribus 44（Blender 0）；H' Phase-2 最佳学习仍为 M574（387 样本 1.015 px/4.766 键/≤1 键 0.20/clamp MAE 3.55），远低于 M565 手工通用反馈 18/20（非学习）；GIMP 留出零训练/零调参；13.7M 非 10⁸/10¹⁰；10¹⁰ 未测；不宣称 H' 或任意界面已解。

## 2. 边界

- 诊断/小试采（0 训练）；不改既有结果/数据；不宣称 H' 或任意界面已解。

## 3. 下一步（`M593`：M592 收口 + 路线 B 关闭/H' Phase-2 负边界最终总结——报告 §6.3.14 + M486 §8 更新；只读文档；0 训练/0 采集）

- 预注册草案：只读更新 `M5_REAL_GUI_REPORT.md` §6.3.14（M592 结果 0/2 selection_failed、diag_log 大饱和区域 419k/24.8k、裁剪未修复；路线 B 关闭；H' Phase-2 最终负边界：最佳学习 M574 1.015 px/4.766 键/≤1 键 0.20 vs M565 手工 18/20；未来需预注册新骨干/新任务族/新数据来源）、`M486_CLAIM_GAP_ANALYSIS.md` §8（Route B closed / boundary），changelog v3.38、GOAL v3.11、`M593_RESULTS.md`；判定 593-ok = 文档更新且 check_status_numbers 通过；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M592：Blender 视口裁剪诊断+2 任务试采 **592-diag-ok** 但 0/2 valid 仍 `selection_failed`（裁剪后仍检到大饱和区域 419k/24.8k；未修复；按预注册关闭 Blender 路线 B；0 训练/189.5s live） |
