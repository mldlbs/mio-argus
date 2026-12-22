# M473 结果：Blender 旋转策略 v1 训练 **473-ok（训练完成；指标仅部分 learnable）**——127,009 参数留出 x MAE 15.64°（≈1 键）、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5；GPU 44.9s

> 日期：2026-12-22（今日训练 190.1/600 分钟；采集 2、cap null）　预注册：`M473_PREREG.md`（473-ok = 1 次训练完成、留出指标与检查点保存；是否 learnable 由指标呈现）
> 成本：**0 采集、1 次训练**（GPU 44.9s = 0.75 分钟；墙钟 46.3s）；今日训练预算 **190.8/600 分钟**、训练次数 **119**、采集 **2（cap null）**。

---

## 1. 结果（数据 M472 旋转 30 任务/30 步（15° 网格）；dense 训练 345 对 / 留出 task%5==0 expanded 评估 80 对（任务 5,10,15,20,25,30）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(pred/180)，AdamW wd=0.1 lr3e-4 余弦 400 epochs batch32 clip5 GPU seed0；x_norm 180、step 15°、max_keys 8、bounds [−150,150]）

| 指标 | 值 |
|---|---:|
| 参数量 | 127,009 |
| 训练对 / 留出对 | 345 / 80 |
| x MAE（度） | **15.6410**（≈1.04 个 15° 键） |
| dose exact | **0.5125** |
| hit±1 | **0.8375** |
| near_target_exact（n=30） | **0.6333** |
| zero_true / zero_pred | 6 / 6 |
| no_op precision / recall | 0.5 / 0.5 |
| train_s（GPU） | 44.9 |

- **判定 473-ok**：训练完成，留出指标与检查点保存（`artifacts/computer_use/m5v/sprint3_blender_rot_v1/policy_blender_rot_v1_m473.pt`；`results/computer_use/m473_blender_rot_policy_v1.json`）。
- **诚实结论：仅部分 learnable（弱于 x/z 平移模板的完美）**——训练 loss 400 ep 仍 ~7.06（x/z 模板 ~0.00002）；留出 exact 0.5125 / hit±1 0.8375 / MAE ≈1 键。
- **可能原因（假设，待验证）**：品红立方体绕 z 轴旋转具有 **90° 对称性**（0°/90°/180°/270° 视觉几乎相同，15° 与 105° 等亦近似相同），绝对角度从单张截图**部分不可观测**；另有 dense 配对仅 345 对/30 张训练截图、角度网格 15° 较粗。这构成第三任务类型的**真实边界**：不是所有非平移变换都能用对称物体的截图唯一确定目标状态。
- 1 次训练 GPU 44.9s（0.75 分钟）；今日累计训练 119 次 190.8 分钟。

## 2. 边界

- 离线第三任务类型（旋转）v1；单 seed0；立方体 90° 对称性可能造成不可观测歧义；0 live；0 采集。

## 3. 下一步（`M474`：旋转策略 v1 live 10 任务验证——观察实际行为/边界；0 训练/0 采集）

- 预注册草案：沿用 M472 旋转协议（15° 网格、`R Z <deg> Enter`、headless rotation_euler 校验），10 新任务 seed28（排除 M472 配对）；策略循环 ≤8 步 392×248 截图 + target_deg/180 → pred_deg → dose=clamp(round((target−pred)/15),−8,8) 键 → `R Z (dose×15) Enter`；**success |final−target|≤7.5°（半个键步长，因策略离散误差约 1 键；同时报告 ≤1° 严格口径）**；**判定 474-ok = 10 任务完成且报告实际成功率/误差（strong/partial/fail 按实际）**；结果 `results/computer_use/m474_blender_rot_live_eval.json` + `M474_RESULTS.md`；0 训练/0 采集；stop_rule ≤15 分钟、QGIS canonical 恢复、只杀自己 pid。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M473：Blender 旋转（第三任务类型）策略 v1 **473-ok**（训练完成；127,009 参数；345/80 对；x MAE 15.64°、exact 0.5125、hit±1 0.8375、near 0.6333、no_op 0.5/0.5；GPU 44.9s=0.75 分钟；仅部分 learnable，疑因立方体 90° 对称不可观测；0 采集）；下一步 M474 旋转策略 live 10 任务 |
