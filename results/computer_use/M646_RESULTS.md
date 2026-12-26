# M646 结果：训练域数据扩增——Scribus v1 seed63 Phase-1 Task A 采集 **646-collect-ok**——20/20 valid、27 步、107 帧/87 unique（20 个 duplicate groups 全部为 intentional `noop_01 == last stepXX_post` 身份帧，哈希核验；0 accidental dup、0 bad png）、检测器 tol 0.002 匹配 20/20、无残留/QGIS canonical ok、366.2s（6.1 分钟）；0 训练、1 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2→3、cap null 不限）　预注册：`M646_PREREG.md`（646-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok）
> 成本：**0 训练、1 次采集（366.2s = 6.1 分钟）**；训练域数据（Scribus），GIMP 留出集未触碰。

## 1. 采集结果（`experiments/computer_use/m646_scribus_seed63_collect.py` → `results/computer_use/m646_scribus_seed63_collection.json`；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/scribus_v1_seed63/`）

| 指标 | 值 |
|---|---|
| 任务 / valid | 20 / **20**（reset_ok、selection、success、target_template 全通过） |
| 步骤总数 / 帧数 | 27 步 / 107 png（87 unique；20 duplicate groups 全部为 `noop_01 == last stepXX_post` intentional 身份帧，哈希核验；0 accidental dup、0 bad png） |
| 帧类型完整性 | frame_types_ok True（pre/target_template/stepXX_post/noop_01/undo 全有） |
| 泛型检测器校准 | 20/20 成功（tol 0.002 rate 1.0）；abs_center_diff median 0.0001；noop 差 0.0；changed 0.197；undo 0.043 |
| wrong-template FP（20 对） | 3/20 = 0.15（仅统计） |
| 环境 | remaining_pids []、QGIS canonical ok（scale 318059.1985） |
| 秒数 / verdict | 366.2s / **collected-ok**（脚本模板初判 partial 因未区分 intentional 身份帧；已按预注册判据 20/20 valid + JSON/MD + 无残留 + QGIS ok 更正并在 `summary.verdict_note` 记录，指标未改） |

- 说明：seed63 是训练域新增 seed；计划 M647 Inkscape seed63、M648 Blender seed63，之后训练样本由 387 扩至约 500（+~120），供 M643/后续训练额度使用；GIMP 留出集零训练/零调参。

## 2. 下一步（`M647`：训练域数据扩增——Inkscape v7 seed63 Phase-1 Task A 采集 20 任务；0 训练、1 采集；~6–10 分钟）

- 预注册草案：`experiments/computer_use/m647_inkscape_seed63_collect.py`（参数化自 `m573_inkscape_seed62_collect.py`：SEED=63、N_TASKS=20、新 OUT `results/computer_use/m647_inkscape_seed63_collection.json`、数据目录 `inkscape_v7_seed63`、scratch `m647_*`；同协议 pre/target_template/stepXX_post/noop_01/undo、冻结 M550 检测器校验、去重/FP/FNR；不改 GIMP 数据）；判定 647-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；0 训练。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M646：训练域扩增 Scribus seed63 采集 **646-collect-ok**（20/20 valid、27 步、107 帧/87 unique、20 intentional identity dups、0 accidental dup、检测器 20/20、无残留/QGIS ok、366.2s；0 训练 1 采集） |
