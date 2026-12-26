# M647 结果：训练域数据扩增——Inkscape v7 seed63 Phase-1 Task A 采集 **647-collect-ok**——20/20 valid、29 步、109 帧/89 unique（20 个 duplicate groups 全部为 intentional `noop_01 == last stepXX_post` 身份帧，0 accidental dup、0 bad png）、检测器 tol 0.002 匹配 18/20（0.90，中心差中位 0.0/max 0.0041）、无残留/QGIS canonical ok、484.0s（8.07 分钟）；0 训练、1 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 3→4、cap null 不限）　预注册：`M647_PREREG.md`（647-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok）
> 成本：**0 训练、1 次采集（484.0s = 8.07 分钟）**；训练域数据（Inkscape），GIMP 留出集未触碰。

## 1. 采集结果（`experiments/computer_use/m647_inkscape_seed63_collect.py` → `results/computer_use/m647_inkscape_seed63_collection.json`；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/inkscape_v7_seed63/`）

| 指标 | 值 |
|---|---|
| 任务 / valid | 20 / **20**（reset_ok、selection、success、target_template 全通过） |
| 步骤总数 / 帧数 | 29 步 / 109 png（89 unique；20 duplicate groups 全部 intentional noop=last_post 身份帧；0 accidental dup、0 bad png） |
| 帧类型完整性 | frame_types_ok True（pre/target_template/stepXX_post/noop_01/undo 全有） |
| 泛型检测器校准（tol 0.002） | 18/20 = 0.90 匹配；abs_center_diff median 0.0 / max 0.0041；noop 差 0.0；changed 2.114；undo 0.615 |
| wrong-template FP（380 对） | 5/380 = 0.0132（仅统计） |
| 环境 | remaining_pids []、QGIS canonical ok（scale 318059.1985） |
| 秒数 / verdict | 484.0s / **collected-ok** |

- 说明：seed63 训练域扩增第二 app 完成（Scribus M646 + Inkscape M647；下一步 Blender M648），之后训练样本由 387 扩至约 500（+~120）供 M643/后续训练额度使用；GIMP 留出集零训练/零调参。

## 2. 下一步（`M648`：训练域数据扩增——Blender v1 seed63 Phase-1 Task A 采集 20 任务；0 训练、1 采集；~6–10 分钟）

- 预注册草案：`experiments/computer_use/m648_blender_seed63_collect.py`（草稿已参数化自 m573_blender_seed62_collect.py：SEED=63、N_TASKS=20、新 OUT `results/computer_use/m648_blender_seed63_collection.json`、数据目录 `blender_v1_seed63`、scratch `blender_scratch/m648_blends`；同 Phase-1 Task A 协议；不改 GIMP）；判定 648-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok；0 训练。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M647：训练域扩增 Inkscape v7 seed63 采集 **647-collect-ok**（20/20 valid、29 步、109 帧/89 unique、20 intentional identity dups、0 accidental dup、检测器 18/20=0.90、无残留/QGIS ok、484.0s；0 训练 1 采集） |
