# M632 结果：GIMP seed62 全新评估专用留出集采集 **632-collect-ok**——20/20 valid、109 帧/89 unique（20 intentional dup）、0 accidental dup、0 bad png、M550 检测器 tol 0.004 匹配 20/20（中心差 median 0.0/max 0.0012）、wrong-appearance FPR 0.0763、无残留、QGIS canonical ok、1096.4s（18.27 分钟）；1 次采集、0 训练

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1→2、cap null）　预注册：`M632_PREREG.md`（632-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok）
> 成本：**0 训练、1 次采集（1096.4s = 18.27 分钟）**；仅评估用途（eval-only，绝不进入训练/调参）。

## 1. 采集结果（`experiments/computer_use/m632_gimp_seed62_eval_collect.py` → `results/computer_use/m632_gimp_seed62_eval_collection.json`；数据 `artifacts/computer_use/m5v/phase1_screenshot_target_v1/gimp_v1_seed62_eval/`）

| 指标 | 值 |
|---|---|
| 任务 / valid | 20 / **20**（reset_ok、selection、success、target_template 全通过） |
| 步骤总数 / 帧数 | 29 步 / 109 png（89 unique；20 intentional identity dups；0 accidental dup；0 bad png） |
| 帧类型完整性 | frame_types_ok True（pre/target_template/stepXX_post/noop_01/undo 全有） |
| 冻结 M550 检测器（tol 0.004） | 20/20 成功匹配（rate 1.0）；abs_center_diff median 0.0 / max 0.0012 |
| noop 差 / changed 差 / undo 差 | 0.0 / 0.111 / 0.028（median） |
| wrong-appearance FP（all 380 对 / diff-target 378 对） | 29/380 = 0.0763 / 27/378 = 0.0714（仅评估统计，不调参） |
| 环境 | remaining_pids []、QGIS canonical ok（scale 318059.1985） |
| 秒数 / verdict | 1096.4s / **collected-ok** |

- 说明：seed62 是第三套独立评估留出任务规格（seed60/seed61 数据与既有结果未改动）；M633 将在 seed62 上冻结评估预注册配置（triple/five/six/five_12345/quads），M634 在 seed62 任务规格上 live 复现 five_12345 两轮纯学习闭环。

## 2. 下一步（`M633`：GIMP seed62 全新留出集冻结离线评估预注册学习配置；0 训练/0 采集；~2 分钟）

- 预注册草案：`experiments/computer_use/m633_gimp_seed62_eval_frozen_configs.py`（已写好，基于 m624 参数化至 seed62）：加载六个 checkpoint（seed0..5，6×13.7M=82.2M <1e8）；对 M632 seed62 20 任务：pre_png + target_template_png → 冻结 M550 generic_center 得 d_true；px_per_key 由采集 pre→final 中心位移/total_dose 估计；TTA=0.5*(f(x)−f(flip(x)))；平行评估 triple_012、five_01234、five_12345、six_012345、quad_1234、quad_2345、seed5_tta 的视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；对照 seed61（five_12345 0.263 px/≤1 键 0.50/MAE 0.50；six 0.365 px/0.35/0.70；triple 0.614 px/0.10/1.45）与 seed60；判定 **633-ok = seed62 n≥15 评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；GIMP 留出不调参/不选模型。

## 3. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M632：GIMP seed62 评估专用留出采集 **632-collect-ok**（20/20 valid、109 帧/89 unique、0 accidental dup、M550 检测器 20/20 匹配、wrong-appearance FPR 0.0763、无残留/QGIS ok、1096.4s；0 训练 1 采集） |
