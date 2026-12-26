# M633 预注册（GIMP seed62 第三套独立留出集冻结离线评估预注册学习配置 triple/five/six/quad TTA；0 训练/0 采集；~2 分钟）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2、cap null；本步 **0 训练、0 采集**，仅离线模型推理；墙钟 ≤10 分钟；距 last_run 11 分钟 <20 分钟，按防抖动仅小额离线工作）
> 背景：M632 已采集 GIMP seed62 评估专用留出 20 任务（20/20 valid，eval-only）；M633 在其上冻结评估预注册配置，平行报告各配置（不选模型/不调参），检验 five_12345 优势与 six 提升是否在第三套独立任务规格上复现。
> - `experiments/computer_use/m633_gimp_seed62_eval_frozen_configs.py`：加载六个 checkpoint（seed0..5，6×13.7M=82.2M <1e8）；对 M632 seed62 20 任务：`pre_png`+`target_template_png` → 冻结 M550 `generic_center` 得 `d_true`；`px_per_key` 由采集 pre→final 中心位移/total_dose 估计；TTA=`0.5*(f(x)−f(flip(x)))`；平行评估 `triple_012`、`five_01234`、`five_12345`、`six_012345`、`quad_1234`、`quad_2345`、`seed5_tta` 的视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
> - 对照 seed61（five_12345 0.263 px/≤1 键 0.50/MAE 0.50；six 0.365 px/0.35/0.70；five_01234 0.425 px/0.25/1.00；triple 0.614 px/0.10/1.45）与 seed60，仅参照不用于选择；
> - 判定 **633-ok = seed62 n≥15 评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；GIMP 留出不调参/不选模型。
> `moves:` H' 评估完整性：在第三套独立 GIMP seed62 评估留出上冻结评估预注册学习配置（0 训练/0 采集）。
> `expected_delta:` m633 JSON + M633_RESULTS.md：seed62 各配置指标（triple/five/six/quads）与 seed61/60 对照；GOAL v3.51；changelog v3.78；判定 633-ok；0 训练/0 采集。
> `stop_rule:` ≤10 分钟离线推理；0 训练、0 采集、不启动应用；不改 M632 采集数据与 seed60/61 数据；不调参/不选模型；保存 JSON；GIMP seed62 仅评估。

## 1. 判定（锁定）
- **633-ok**：seed62 n≥15 评估完成 + JSON/MD + check_status_numbers 通过；
- **partial**：n<15 或缺项；**fail**：无法评估。

## 2. 边界
- GIMP seed62 仅评估留出；各配置平行报告不选模型；82.2M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
