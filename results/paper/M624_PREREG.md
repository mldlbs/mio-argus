# M624 预注册（GIMP seed61 全新独立留出集上冻结离线评估预注册学习配置 triple/five/six/quad TTA；0 训练/0 采集；~2 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1、cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；距 last_run <20 分钟，按防抖动仅小额离线工作）
> 背景：M621 在 GIMP seed60 上 post-hoc five_12345 TTA 0.280 px/≤1 键 0.50 优于预注册主配置 six 012345（0.355 px/≤1 键 0.30），存在 seed60 选模型/winner's-curse 争议。M623 已采集全新独立 GIMP seed61 评估专用留出 20 任务（eval-only），M624 在其上冻结评估预注册配置，不据结果调参/选模型。
> - `experiments/computer_use/m624_gimp_seed61_eval_frozen_configs.py`：加载六个 checkpoint（seed0..5，M574/M609/M615/M621，6×13.7M=82.2M <1e8）；对 M623 seed61 20 任务：`pre_png`+`target_template_png` → 冻结 M550 `generic_center` 得 `d_true=c_tpl−c_pre`；`px_per_key` 由采集数据 pre→final 中心位移 / total_dose 估计（记录 median/min/max）；TTA=`0.5*(f(x)−f(flip(x)))`；平行评估 `triple_012`、`five_01234`、`five_12345`、`six_012345`、`quad_1234`、`quad_2345`、`seed5_tta`；报告视觉 px MAE/max、键当量 MAE、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
> - 对照 seed60 数字（仅参照，不用于选择）：five 0.388 px/1.894/0.35；six 0.355 px/1.715/0.30；post-hoc five12345 0.280 px/1.358/0.50；
> - 判定 **624-ok = seed61 n≥15 评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；GIMP 留出不调参/不选模型（各预注册配置平行报告，结论按实际泛化情况如实记录）。
> `moves:` H' 评估完整性：在全新独立 GIMP seed61 评估留出上冻结评估预注册学习配置（0 训练/0 采集）。
> `expected_delta:` m624 JSON + M624_RESULTS.md：seed61 各配置指标（triple/five/six/quads）及与 seed60 对照；GOAL v3.42；changelog v3.69；判定 624-ok；0 训练/0 采集。
> `stop_rule:` ≤10 分钟离线推理；0 训练、0 采集、不启动应用；不改 M623 采集数据与 seed60 数据；不调参/不选模型；保存 JSON；GIMP seed61 仅评估。

## 1. 判定（锁定）
- **624-ok**：seed61 n≥15 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：n<15 或缺项；**fail**：无法评估。

## 2. 边界
- GIMP seed61 仅评估留出；各配置平行报告不选模型；82.2M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
