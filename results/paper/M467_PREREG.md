# M467 预注册（Blender x+z 多模板联合单策略探针——同一 127,009 参数策略联合训练两模板；1 次训练，0 采集）

> 日期：2026-12-22（今日训练 188.6/600 分钟；采集 1、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1.5–2 分钟 GPU）；墙钟 ≤20 分钟）
> 背景（纠偏深化）：M465/M466 已证明单独训练的 z 轴策略可学并可 live 10/10 strong。本步检验**同一 127,009 参数像素策略**能否同时覆盖 Blender 两个任务模板（x 水平 M411 数据集 + z 竖直 M464 数据集），分别在各模板留出 task%5==0 上评估，判断“单策略多模板”是否成立或互相干扰。
> `moves:` 任务族多样性：Blender x+z 多模板联合单策略探针（同一 127,009 参数 policy，1 次训练）。
> `expected_delta:` 合并 Blender x 模板（`sprint3_blender_v1/manifest.json`，dense 训练/expanded 留出，bounds [−8,8]）与 z 模板（`sprint3_blender_z_v1/manifest.json`，dense 训练/expanded 留出，bounds [−6,6]）训练配对；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE，x_norm 20、step 1.0、max_keys 8，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；分别在 x 留出与 z 留出评估 x MAE/dose exact/hit±1/near_target_exact/no_op；对照单独策略（x M447 0.0003/exact 1.0；z M465 0.0004/exact 1.0）；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_xz_joint_m467.pt` + `results/computer_use/m467_blender_xz_joint_policy.json` + `M467_RESULTS.md`；**判定 467-ok = 联合训练完成且两模板留出指标完整保存**；0 采集。
> `stop_rule:` ≤20 分钟；1 次训练、0 采集；只用 M411/M464 既有真实 PNG（无合成图像）；两模板留出均 task%5==0；保存检查点/结果；不重训 Florence。

## 1. 判定（锁定）
- **467-ok**：1 次联合训练完成、x 与 z 两套留出指标完整保存（是否互相干扰由指标呈现）；
- **partial**：训练完成但指标缺失；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线多模板联合单策略探针；0 live；0 采集；不重训 Florence。
