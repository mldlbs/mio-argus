# M440 预注册（四类别训练轮数消融——200 vs 800 epochs，expanded single-head seed0；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 4.8/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~10–12 分钟）；墙钟 ≤25 分钟）
> 背景：M437–M439 已确认 single-head 127,009 参数、expanded 目标配对（orig+old+near）在四类别占优；当前配方 400 epochs 为基线。本步检验训练轮数预算：**200 epochs vs 800 epochs**（同 expanded 配对/固定留出/task%5==0），看 400 epochs 是否接近最优点、800 epochs 是否进一步改善 Inkscape/GIMP、200 epochs 是否已够用于 Scribus/Blender。
> `moves:` M5-V 训练吞吐+配方验证：四类别轮数消融 200 vs 800 epochs（8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/expanded 配对/固定留出 task%5==0）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，lr3e-4 余弦、batch32 grad clip5 GPU；对每类别分别训练 **200 epochs** 与 **800 epochs**（各 1 次 = 8 次训练；0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；与 400 epochs 基线（M437/M439 expanded seed0）对照；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_exp{200,800}_m440.pt` + `results/computer_use/m440_epoch_ablation.json` + `M440_RESULTS.md`；**判定 440-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤25 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **440-ok**：4 类别 × 2 轮数 = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线轮数消融；0 live；0 采集；不重训 Florence。
