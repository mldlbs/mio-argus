# M649 结果：M648 partial 收口 + 扩增数据集核对计划 **649-ok**——报告 §6.3.31 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 5 cap null）　预注册：`M649_PREREG.md`（649-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.31：seed63 训练域三 app 扩增汇总表（Scribus 20/20 valid、27 步、107/87 帧、20 intentional noop=post、检测器 20/20、366.2s；Inkscape 20/20 valid、29 步、109/89 帧、20 intentional、检测器 18/20=0.90、484.0s；Blender 19/20 valid、20 步、99/75 帧、20 noop=post+4 pre==undo、检测器 17/19=0.8947、947.2s partial task11 magenta_not_detected；0 bad png、无残留/QGIS ok；共 59 有效任务约 +100–120 样本；GIMP 留出未动）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M649 结论/下一步：M650 扩增数据集构建核对（旧 387 样本 + seed63 三 app 剔除 task11 → ~500 样本 manifest，硬断言无 gimp，per-app/位移分布/无重复；0 训练/0 采集 ~2 分钟）；跨日额度重置后先 M643 seed6 加权损失（原 387 预注册），再视结果训练 seed7（扩增数据，单独预注册）。
- `GOAL_MILESTONES.md` v3.66；报告 changelog v3.93；判定 **649-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M650`：扩增数据集构建核对——合并旧 387 + seed63 三 app（剔除 Blender task11）为 ~500 样本 manifest；0 训练/0 采集；~2 分钟）

- 预注册草案：`experiments/computer_use/m650_expanded_dataset_check.py`：读 m574 `build_combined_samples()` 得旧 387 样本（seed60/61/62 三 app）；读 m646/m647/m648 seed63 collection JSON 的行（剔除 Blender task11 及任何 success=False/缺 target_template 行），按与 m574/m552 Phase-1 相同规则从 pre/step post 帧 + target_template 构造样本（d_norm=center(tgt)−center(cur) 等；与 m574 构造逻辑对齐，若需要读取 m552/m574 源码函数重建）；合并 manifest 到 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/expanded_seed63_manifest.json`（gitignored artifacts）并输出核对摘要 `results/computer_use/m650_expanded_dataset_check.json`：总样本数、旧/新增各 app 样本数、位移分布（≤5/6–12/>12 键）、硬断言无 gimp 路径/词、帧路径存在性、无重复；**判定 650-ok = manifest 构建 + 核对完成 + check_status_numbers 通过**；0 训练/0 采集；不调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M649：M648 partial 收口 + 扩增数据集核对计划 **649-ok**（报告 §6.3.31 + M486 §8 + GOAL v3.66 + changelog v3.93；只读；0 训练/0 采集） |
