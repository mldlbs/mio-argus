# M623 结果：GIMP seed61 全新评估专用留出集采集 **623-collect-ok**——20/20 valid、106 帧/86 unique（20 intentional dup）、0 accidental dup、0 bad png、M550 检测器 tol 0.004 匹配 20/20（中心差 0.0）、无残留、QGIS canonical ok、1073.7s（17.9 分钟）；1 次采集、0 训练

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 0→1、cap null）　预注册：`M623_PREREG.md`（623-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok）
> 成本：**0 训练、1 次采集（1073.7s = 17.9 分钟）**；仅评估用途（eval-only，绝不进入训练/调参）。

## 1. 采集结果（`experiments/computer_use/m623_gimp_seed61_eval_collect.py` → `results/computer_use/m623_gimp_seed61_eval_collection.json`；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed61_eval/`）

| 指标 | 值 |
|---|---|
| 任务 / valid | 20 / **20**（reset_ok、selection、success、target_template 全通过） |
| 步骤总数 / 帧数 | 26 步 / 106 png（86 unique；20 intentional identity dups；0 accidental dup；0 bad png） |
| 帧类型完整性 | frame_types_ok True（pre/target_template/stepXX_post/noop_01/undo 全有） |
| 冻结 M550 检测器（tol 0.004） | 20/20 成功匹配（rate 1.0）；abs_center_diff median 0.0 / max 0.0 |
| noop 差 / changed 差 / undo 差 | 0.0 / 0.092 / 0.029（median） |
| wrong-appearance FP/FNR（380 对） | 48/380 = 0.1263（GIMP 饱和外观跨任务相似，仅评估统计，不调参） |
| 环境 | remaining_pids []、QGIS canonical ok（scale 318059.1985） |
| 秒数 / verdict | 1073.7s / **collected-ok** |

- 说明：seed61 是全新独立评估留出集（M551 seed60 数据/既有结果未改动）；M621 在 seed60 上 post-hoc five_12345 更强存在 winner's-curse 争议，M624 将在 seed61 上冻结评估**预注册配置**（triple 012 / five 01234 / six 012345 / five 12345 / quads），不据评估反馈调参。

## 2. 下一步（`M624`：GIMP seed61 全新留出集上冻结离线评估预注册学习配置——triple/five/six/quad TTA；0 训练/0 采集；~2 分钟）

- 预注册草案：`experiments/computer_use/m624_gimp_seed61_eval_frozen_configs.py`（已写好待评审运行）：加载 M609/M615/M621 六个 checkpoint（seed0..5，6×13.7M=82.2M <1e8）；对 M623 seed61 20 任务：pre_png + target_template_png → 冻结 M550 generic_center 得 d_true=c_tpl−c_pre；px_per_key 由采集数据 pre→final 中心位移/total_dose 估计（记录 pkk median/min/max）；TTA=0.5*(f(x)−f(flip(x)))；评估 triple_012、five_01234、five_12345、six_012345、quad_1234、quad_2345、seed5_tta 的视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；对照 seed60 上 five 0.388 px/≤1 键 0.35、six 0.355 px/0.30、post-hoc five12345 0.280 px/0.50；判定 **624-ok = seed61 n≥15 评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；GIMP 留出不调参/不选模型（各预注册配置平行报告）。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M623：GIMP seed61 评估专用留出采集 **623-collect-ok**（20/20 valid、106 帧/86 unique、M550 检测器 20/20 匹配、wrong-appearance FPR 0.1263、无残留/QGIS ok、1073.7s；0 训练 1 采集） |
