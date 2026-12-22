# M465 预注册（Blender z 轴策略 v1 训练——127,009 参数 single-head，dense 配对，固定留出 task%5==0；1 次训练，0 采集）

> 日期：2026-12-22（今日训练 187.9/600 分钟；采集 1、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1–2 分钟 GPU）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景（纠偏）：M463/M464 已验证并采集 Blender 竖直 z 轴第二任务模板（30 任务、31 步）。本步用与四类别最佳配方同结构（dense 配对 + AdamW wd=0.1 + lr3e-4）训练 z 轴策略 v1，检验同一 127k 像素范式能否学习第二任务模板。
> `moves:` 任务族多样性：Blender z 轴第二任务模板策略 v1 训练（127,009 参数，1 次训练）。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_blender_z_v1/manifest.json`（x_norm 20、step 1.0、max_keys 8、bounds [−6,6]）；dense 训练配对（orig + old ±{3,4,6,8} + near ±{0,1,2} + 额外中间偏移 ±{5,7}，bounds 过滤去重），固定留出 task%5==0 用 expanded 配对评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE（单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_z_v1/policy_blender_z_v1_m465.pt` + `results/computer_use/m465_blender_z_policy_v1.json` + `M465_RESULTS.md`；**判定 465-ok = 训练完成且留出指标完整保存**；1 次训练、0 采集。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时 ≤20 分钟、1 次训练、0 采集；只用 M464 既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；不重训 Florence。

## 1. 判定（锁定）
- **465-ok**：1 次训练完成、留出指标完整保存（learnable/partial 由指标呈现，不预设）；
- **partial**：训练完成但指标缺失；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线第二任务模板策略训练；0 live；0 采集；不重训 Florence。
