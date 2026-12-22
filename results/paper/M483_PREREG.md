# M483 预注册（旋转 v2 非对称 5° 网格策略 v1 训练——127,009 参数 single-head，同 M479 配方；1 次训练/0 采集）

> 日期：2026-12-23（今日训练 0.8/600 分钟；采集 2、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1 分钟 GPU）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M479/M480 非对称旋转（15° 网格、30 任务）离线 x MAE 11.40°、exact 0.6951、live 9/10 strong；剩余差距归因于小数据。M482 已采集 5° 网格 45 任务数据集 v2；本步用**同 M479 配方**训练 5° 网格策略，对照 M479 指标检验更细网格/更多任务是否改善。
> `moves:` 任务族多样性：旋转 v2 5° 网格策略 v1 训练（检验小数据瓶颈；1 次训练）。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/manifest.json`（x_norm 180、step 5°、max_keys 8、bounds [−150,150]）；与 M479 相同 dense/expanded 配对规则（key 偏移 old ±{2,3,4,5,6,8} + near ±{0,1,2} + extra ±{7}，×5°；留出 task%5==0 expanded 评估）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE（度）/dose exact/hit±1/near_target_exact/no_op；对照 M479 15°（x MAE 11.4045、exact 0.6951、hit±1 0.8659、near 0.6667、no_op 0.667/0.667）；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym_5deg/policy_blender_rot_asym_5deg_v1_m483.pt` + `results/computer_use/m483_blender_rot_asym_5deg_policy_v1.json` + `M483_RESULTS.md`；**判定 483-ok = 训练完成且留出指标完整保存**；1 次训练/0 采集。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时 ≤20 分钟、1 次训练、0 采集；只用 M482 既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；不重训 Florence。

## 1. 判定（锁定）
- **483-ok**：1 次训练完成、留出指标与检查点保存（是否改善由指标与 M479 对照呈现）；
- **partial**：训练完成但指标缺失；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线旋转 v2 5° 网格策略训练；0 live；0 采集；不重训 Florence。
