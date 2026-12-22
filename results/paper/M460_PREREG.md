# M460 预注册（最终推荐检查点推理成本复测——4 类别含 GIMP；blocking-instrument；0 训练/0 采集）

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 0、cap null；本步 **0 训练、0 采集**，blocking-instrument 成本测量；墙钟 ≤10 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景（纠偏）：M416 只测了 3 类别旧检查点（Inkscape M396/Scribus M405/Blender M412）；本步用**最终推荐检查点**（Inkscape `inkscape_v7_dense_wd01_bestlr_bs32_m451.pt`、Scribus `scribus_v1_dense_wd01_bestlr_bs64_m451.pt`、Blender `blender_v1_dense_wd01_m447.pt`、GIMP `gimp_v1_dense_wd01_bestlr_s2_m450.pt`）复测模型前向延迟（batch1 median/p95/mean 200 次 + batch8 per-sample 50 次，GPU/CPU，固定真实 392×248 截图），把 1/100 成本论与最终产物绑定。
> `moves:` Blocking-instrument 成本复测：最终推荐检查点（4 类别含 GIMP）模型前向延迟 vs 8B 基线（0 采集）。
> `expected_delta:` 4 类别 × {GPU,CPU} batch1 median/p95/mean ms + batch8 per-sample ms + 相对 8B 基线（19,089ms M135 slow-arm；12,500ms/task M5_LATENCY）与 M416 旧检查点比值；写出 `results/computer_use/m460_final_inference_cost.json` + `M460_RESULTS.md`；**判定 460-measurement-ok = 4 类别 GPU/CPU batch1+batch8 全部测完且 JSON 保存**；0 训练/0 采集。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集/不启动应用）；执行时 blocking-instrument only：模型前向 only（无截图/动作/验证器/应用开销）、≤10 分钟、0 训练/0 采集、不重训 Florence。

## 1. 判定（锁定）
- **460-measurement-ok**：4 类别 × {GPU,CPU} batch1+batch8 测量完成，JSON/MD 保存；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- blocking-instrument；模型前向 only；0 live/0 训练/0 采集。
