# M467 结果：Blender x+z 多模板联合单策略探针 **467-ok**——同一 127,009 参数策略在 x 留出（exact/near/no_op 1.0）与 z 留出（exact/near/no_op 1.0）均完美分类；x MAE 0.0018 / z MAE 0.0061（GPU 88.1s）

> 日期：2026-12-22（今日训练 188.6/600 分钟；采集 1、cap null）　预注册：`M467_PREREG.md`（467-ok = 1 次联合训练完成且两模板留出指标完整保存）
> 成本：**0 采集、1 次训练**（GPU 88.09s = 1.47 分钟；墙钟 ~90s）；今日训练预算 **190.1/600 分钟**、训练次数 **118**、采集 **1（cap null）**。

---

## 1. 结果（合并 Blender x 模板 M411（dense 训练 369 / expanded 留出 68，bounds [−8,8]）+ z 模板 M464（dense 训练 307 / expanded 留出 64，bounds [−6,6]）= 676 训练对；单一 `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE，x_norm 20、step 1.0、max_keys 8，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；两模板留出 task%5==0 分别评估）

| 模板留出 | n 对 | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | 单独策略参照 |
|---|---:|---:|---:|---:|---:|---|---|
| **x 模板** | 68 | **0.0018** | **1.0000** | **1.0000** | **1.0000** | 1.0 / 1.0 | x M447：0.0003 / 1.0 / 1.0 |
| **z 模板** | 64 | **0.0061** | **1.0000** | **1.0000** | **1.0000** | 1.0 / 1.0 | z M465：0.0004 / 1.0 / 1.0 |

- **判定 467-ok**：联合训练完成，x/z 两套留出指标与检查点保存（`artifacts/computer_use/m5v/sprint3_blender_v1/policy_blender_xz_joint_m467.pt`；`results/computer_use/m467_blender_xz_joint_policy.json`）。
- **结论**：
  - **同一 127,009 参数策略可同时覆盖 x 水平与 z 竖直两个任务模板**：两模板留出 dose exact/hit±1/near_target_exact/no_op 均 **1.0**；
  - 连续 x MAE 比单独策略略高（x 0.0018 vs 0.0003；z 0.0061 vs 0.0004），说明两模板共享容量有轻微干扰但仍远优于容差（±0.25）；单策略多模板成立；
  - 这是对“任务族单一”纠偏的进一步回应：不仅新模板可学，且**单策略可同时覆盖多模板**（无需每模板一个网络，虽然单独训练精度更高）。
- 1 次训练 GPU 88.09s（1.47 分钟）；今日累计训练 118 次 190.1 分钟。

## 2. 边界

- 离线单一联合训练（seed0）；两模板 x/z 同属 Blender、图像/控制相似（仅轴向与视野尺度不同）；不宣称跨应用多模板通用；0 live；0 采集。

## 3. 下一步（`M468`：联合策略 live 验证——x 10 任务 + z 10 任务（20 live 任务，seed26）；0 训练/0 采集）

- 预注册草案：加载 `policy_blender_xz_joint_m467.pt`（x_norm 20、step 1.0、max_keys 8）；x 模板 10 新任务 seed26（排除 M411 manifest）/z 模板 10 新任务 seed26（排除 M464 manifest）；各自 M411/M464 live 协议（x: ortho_scale 4.0、G X dose、tol 0.25；z: ortho_scale 16.0、G Z dose、tol 0.25；选区校验 Esc/重检/悬停/最多 5 次），策略循环 ≤8 步；报告 x 成功/步数、z 成功/步数、总 20 任务；**判定 468-ok = 20 任务完成且两模板均 ≥8/10 成功且 restored_ok（resets/selection/无残留/QGIS canonical）**；结果 `results/computer_use/m468_blender_xz_joint_live_eval.json` + `M468_RESULTS.md`；0 训练/0 采集；stop_rule ≤20 分钟。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M467：Blender x+z 多模板联合单策略 **467-ok**（127,009 参数；676 训练对；x 留出 0.0018、z 留出 0.0061，exact/hit1/near/no_op 全 1.0；GPU 88.1s=1.47 分钟；单策略多模板成立；0 采集）；下一步 M468 联合策略 live 20 任务 |
