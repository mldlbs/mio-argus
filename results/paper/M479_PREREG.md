# M479 预注册（旋转 v2 非对称策略 v1 训练——127,009 参数 single-head，同 M473 配方；1 次训练/0 采集）

> 日期：2026-12-23（今日训练 0/600 分钟；采集 1、cap null；本步 **0 采集、1 次训练**（实际 GPU 时长记录，预计 ~1 分钟 GPU）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景（验证对称性假设）：M473 原立方体旋转仅部分 learnable（x MAE 15.641°、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5），假设为 90° 旋转对称不可观测；M477/M478 已用非对称物体（品红 ProbeCube + 双蓝子标记 A/B，hide_select）破缺对称并采集 30 任务/30 步。本步用**完全相同的 127,009 参数 single-head 配方**训练 v2 非对称策略，对照 M473 指标检验假设。
> `moves:` 任务族多样性：旋转 v2 非对称物体策略 v1 训练（检验对称性破缺是否修复部分可学；1 次训练）。
> `expected_delta:` 数据 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/manifest.json`（x_norm 180、step 15°、max_keys 8、bounds [−150,150]）；与 M473 相同 dense/expanded 配对规则（old keys ±{2,3,4,5,6,8} + near ±{0,1,2} + extra ±{7}；留出 task%5==0 expanded 评估）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；报告留出 x MAE（度）/dose exact/hit±1/near_target_exact/no_op；与 M473 原立方体 v1 对照（x MAE 15.641、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5）；保存检查点 `artifacts/computer_use/m5v/sprint3_blender_rot_v2_asym/policy_blender_rot_asym_v1_m479.pt` + `results/computer_use/m479_blender_rot_asym_policy_v1.json` + `M479_RESULTS.md`；**判定 479-ok = 训练完成且留出指标完整保存**；1 次训练/0 采集。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时 ≤20 分钟、1 次训练、0 采集；只用 M478 既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；不重训 Florence。

## 1. 判定（锁定）
- **479-ok**：1 次训练完成、留出指标与检查点保存（是否修复部分可学由指标与 M473 对照呈现）；
- **partial**：训练完成但指标缺失；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线旋转 v2 非对称策略训练；0 live；0 采集；不重训 Florence。
