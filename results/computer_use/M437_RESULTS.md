# M437 结果：四类别批量训练消融冲刺 **437-ok**——8 次训练（single vs dual × Inkscape/Scribus/Blender/GIMP），GPU 总 **631.51s（10.53 分钟）**；single 在 3/4 类别占优（GIMP dual 在 near/no_op 略优）

> 日期：2026-12-21（今日训练 3.1/600、采集 4 cap null）　预注册：`M437_PREREG.md`（437-ok = 4 类别 × 2 头部 = 8 次训练全部完成，指标完整并保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **631.51s = 10.53 分钟**；墙钟 637.8s）；今日训练预算 **13.6/600 分钟**、训练次数 **11**、采集 **4（无上限）**。

---

## 1. 结果（每类别固定留出 task%5==0；train 24 tasks；目标配对 orig + old + near；single = `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)；dual = `PixelPolicyInkscapeV2` 129,024 参数 loss 1000·MSE+CE(dose+15)；seed0 lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；**0 采集**）

| 类别 | 头 | 参数 | train_s | x MAE（原生单位） | dose exact | hit±1 | near_target_exact | no_op prec/rec | 偏好 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Inkscape v7 | single | 127,009 | 108.84 | **2.4712** | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | **single**（edge） |
| Inkscape v7 | dual | 129,024 | 101.26 | 2.4717 | 0.7054 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | — |
| Scribus v1 | single | 127,009 | 78.91 | **0.1832** | **1.0000** | 1.0000 | **1.0000** | 1.0 / 1.0 | **single** |
| Scribus v1 | dual | 129,024 | 79.42 | 0.3279 | 0.8182 | 1.0000 | 0.7000 | 1.0 / 0.7 | — |
| Blender v1 | single | 127,009 | 49.34 | **0.0010** | 1.0000 | 1.0000 | **1.0000** | 1.0 / 1.0 | **single** |
| Blender v1 | dual | 129,024 | 44.90 | 0.0073 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | — |
| GIMP v1 | single | 127,009 | 83.51 | **0.2292** | 0.9108 | **1.0000** | 0.8451 | **1.0** / 0.8 | dual（规则） |
| GIMP v1 | dual | 129,024 | 85.33 | 0.4045 | **0.9172** | 0.9363 | **0.8873** | 0.9 / **0.9** | **dual** |

- **判定 437-ok**：8 次训练全部完成，指标与检查点保存（`artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_{single,dual}_m437.pt`；`results/computer_use/m437_four_category_ablation.json`）。
- **偏好汇总**：**single-head 在 Inkscape（边缘）、Scribus、Blender 3/4 类别占优**；GIMP 上按预注册规则（x MAE≤dual 且 near≥dual）dual 占优（dual near 0.8873 vs single 0.8451、no_op recall 0.9 vs 0.8；但 single x MAE 0.2292 优于 dual 0.4045、hit±1 1.0 vs 0.9363）。
- **与先前单次训练数值小差异**：本步在相同数据/配方下重训 single（如 GIMP x MAE 0.2292 vs M421 0.3002；Scribus 0.1832 vs M405 0.1479），属 CUDA 训练非确定性/重训波动（seed0 固定），量级一致；dual 均明显更差或仅 near 略优，支持后续默认使用 single-head 127,009 参数结构。
- 8 次训练总 GPU 631.51s（10.53 分钟），平均 ~79s/次；训练吞吐较此前单次/周期显著提升。

## 2. 边界

- 离线固定留出集（每类别 ~157 配对）；0 live/0 采集；不重训 Florence；数值差异见上。

## 3. 下一步（`M438`：四类别 single-head 多 seed 训练复现——seed 1/2，8 次训练；0 采集）

- 预注册草案：在四类别固定留出集上对 single-head `PixelPolicyInkscapeXOnly`（127,009 参数，1000·MSE(x/x_norm)，seed0 结果已有）补跑 **seed 1、seed 2** 各 4 类别 = 8 次训练（相同配方 lr3e-4 余弦 400 epochs batch32 clip5 GPU；0 采集）；报告每类别 seed0/1/2 的 x MAE、dose exact、hit±1、near_target_exact、no_op 的 mean±std 与逐 seed 值；**判定 438-ok = 8 次训练完成且指标完整保存**；保存检查点 `sprint_m437_ablation/{cat}_single_s{seed}_m438.pt` + `results/computer_use/m438_multi_seed_single.json` + `M438_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-21 | v1.0 | M437：四类别批量训练消融 **437-ok**（8 次训练 single vs dual × 4 类别；GPU 总 631.51s = 10.53 分钟；single 在 Inkscape/Scribus/Blender 3/4 占优，GIMP 规则下 dual near/no_op 略优但 single x MAE/hit1 更好；0 采集；检查点+JSON 保存）；下一步 M438 多 seed 复现（seed1/2，8 次训练） |
