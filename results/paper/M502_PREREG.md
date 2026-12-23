# M502 预注册（Scribus 右边界/过冲失败离线只读诊断——既有 collection PNG 上检查策略预测偏差；0 训练/0 采集）

> 日期：2026-12-23（今日训练 2.1/600 分钟；采集 2、cap null；本步 **0 训练、0 采集**，blocking-instrument 只读离线前向；墙钟 ≤15 分钟）
> 背景：M498 live 扩样 Scribus 18/20，2 次失败（task13 start209→target221、task18 start212→target234）均发生在近右边界且策略越过目标后仍预测正 dose（M498 诚实边界）。本步在**既有** Scribus v1 collection 数据集（`artifacts/computer_use/m5v/sprint3_scribus_v1`，30 tasks/46 steps PNG）上加载 best 检查点（`scribus_v1_dense_wd01_bestlr_bs64_m451.pt`，`PixelPolicyInkscapeXOnly`，x_norm=400），做只读离线诊断：
> 1) 对每个有效 step 的原 target 做预测：pred_x、pred_dose vs true dose，按 x_before 分箱（<120 / 120–160 / 160–190 / ≥190 近右边界）比较 x 偏差（pred_x−x_before）、方向正确率、dose exact/MAE；
> 2) 合成 target 探针（不改数据/不训练）：对每个 step PNG 取 target=x_before±2/±6 与 orig_target（截断 [12,236]），比较近右边界（x_before≥190）与其余子集在**目标低于当前 x（应向左）**时的符号正确率与偏差——直接检验“越过目标后仍预测正 dose”的偏差是否存在、是否局限近右边界。
> `moves:` 主命题 P2 残余：Scribus 右边界/过冲失败的只读离线诊断（0 采集、0 训练）。
> `expected_delta:` 写出 `results/computer_use/m502_scribus_right_boundary_diagnosis.json` + `M502_RESULTS.md`：逐 step 预测 + 分箱汇总（偏差/方向正确率/exact/MAE）+ 合成 target 探针（特别是 target<x_before 时近右与其余子集符号正确率）+ 结论（是否存在系统性右边界偏差、是否值得后续修复）；**判定 502-diagnosis-ok = 分析 ≥30 个既有 PNG step 且含近右边界子集并保存 JSON**；0 训练/0 采集。
> `stop_rule:` ≤15 分钟离线前向（既有检查点 + 既有 PNG）；不启动应用、不采集、不训练、不下载模型；不改既有结果 JSON；中断则保存部分 JSON。

## 1. 判定（锁定）
- **502-diagnosis-ok**：分析 ≥30 个既有 PNG step + 近右边界子集 + JSON/MD 保存；
- **partial**：部分完成；**fail**：无法加载检查点/数据。

## 2. 边界
- 只读离线诊断（collection PNG 非 live 失败截图；live 未保存截图）；诊断结论仅提示假设，不宣称因果；0 训练/0 采集。
