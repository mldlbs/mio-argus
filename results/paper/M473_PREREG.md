# M473 预注册（Blender 旋转策略 v1 训练——127,009 参数 single-head，dense 配对，固定留出 task%5==0；1 次训练/0 采集）

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 2、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1 分钟 GPU）；墙钟 ≤20 分钟）
> 背景（纠偏深化）：M471 验证旋转链路、M472 采集旋转数据集（30 任务/30 步，15° 网格）。本步用同款 127,009 参数 single-head 像素策略在**第三任务类型（旋转/非平移变换）**上训练，检验像素策略范式能否从平移扩展到角度控制。
> `moves:` 任务族多样性：Blender 旋转（第三任务类型，非平移变换）策略 v1 训练（127,009 参数，1 次训练）。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/manifest.json`（x_norm 180、step 15.0°、max_keys 8、bounds [−150,150] 度）；训练配对以 key 偏移定义：**dense**（orig + old keys ±{2,3,4,5,6,8} + near keys ±{0,1,2} + 额外 ±{7}，按 bounds 过滤去重）与**expanded**（orig+old+near）；固定留出 task%5==0 用 expanded 配对评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred_deg/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE（度）、dose exact/hit±1、near_target_exact、no_op precision/recall；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_rot_v1/policy_blender_rot_v1_m473.pt` + `results/computer_use/m473_blender_rot_policy_v1.json` + `M473_RESULTS.md`；**判定 473-ok = 训练完成且留出指标完整保存**；1 次训练、0 采集。
> `stop_rule:` ≤20 分钟；1 次训练、0 采集；只用 M472 既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；不重训 Florence。

## 1. 判定（锁定）
- **473-ok**：1 次训练完成、留出指标与检查点保存（是否 learnable 由指标呈现）；
- **partial**：训练完成但指标缺失；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线第三任务类型（旋转）策略训练；0 live；0 采集；不重训 Florence。
