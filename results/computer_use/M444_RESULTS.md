# M444 结果：四类别 AdamW wd 0.1 多 seed 复现 **444-ok**——seed 1/2 共 8 次训练，GPU 总 **534.84s（8.91 分钟）**；GIMP 提升稳定（near 0.9014±0.0、exact 0.9384±0.003），Blender/Inkscape 持平或略优，Scribus 略逊于 Adam

> 日期：2026-12-22（今日训练 42.6/600、采集 0 cap null）　预注册：`M444_PREREG.md`（444-ok = seed1/2 × 4 类别 = 8 次训练全部完成，指标与 seed0 对照 mean/std 完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **534.84s = 8.91 分钟**；墙钟 538.8s）；今日训练预算 **51.5/600 分钟**、训练次数 **48**、采集 **0（cap null）**。

---

## 1. 结果（四类别 expanded 配对/固定留出 task%5==0；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，lr3e-4 余弦 400 epochs batch32 clip5 GPU；seed 1/2 新训练 + seed0 来自 M443；对照 M438 Adam wd=0 多 seed；0 采集）

| 类别（单位） | seed | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 0 | 2.8093 | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 83.94 |
| | 1 | 3.2304 | 0.6047 | 0.8062 | 0.5000 | 0.6667 / 0.5000 | 83.77 |
| | 2 | 2.3324 | 0.8062 | 0.8062 | 0.7500 | 0.8571 / 0.7500 | 83.69 |
| | **mean±std** | **2.7907±0.3668** | **0.7029±0.0823** | 0.8062±0.0 | **0.6250±0.1021** | 0.7460±0.0809 / 0.6250±0.1021 | — |
| Scribus v1 (pt) | 0 | 0.1772 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 70.87 |
| | 1 | 0.1930 | 0.9416 | 1.0000 | 0.9000 | 1.0 / 0.9 | 70.62 |
| | 2 | 0.2063 | 0.9351 | 1.0000 | 0.9000 | 1.0 / 0.9 | 70.89 |
| | **mean±std** | **0.1922±0.0119** | **0.9589±0.0292** | 1.0000±0.0 | **0.9333±0.0471** | 1.0 / 0.9333±0.0471 | — |
| Blender v1 (units) | 0 | 0.0007 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.78 |
| | 1 | 0.0003 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.73 |
| | 2 | 0.0009 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 39.62 |
| | **mean±std** | **0.0006±0.0002** | **1.0000±0.0** | 1.0000±0.0 | **1.0000±0.0** | 1.0 / 1.0 | — |
| GIMP v1 (px) | 0 | 0.1875 | 0.9363 | 1.0000 | 0.9014 | 1.0 / 0.9 | 73.31 |
| | 1 | 0.2443 | 0.9363 | 1.0000 | 0.9014 | 1.0 / 0.9 | 73.25 |
| | 2 | 0.1282 | 0.9427 | 1.0000 | 0.9014 | 1.0 / 0.9 | 73.27 |
| | **mean±std** | **0.1867±0.0474** | **0.9384±0.0030** | 1.0000±0.0 | **0.9014±0.0** | 1.0 / 0.9±0.0 | — |

- **判定 444-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_wd0.1_s{1,2}_m444.pt`；`results/computer_use/m444_wd01_multiseed.json`）。
- **与 M438 Adam wd=0 多 seed 对照（seed0/1/2 mean±std）**：
  - Inkscape：wd0.1 2.7907±0.3668 vs Adam 2.9460±0.5498（均值更低、方差更小；exact 0.7029 vs 0.7002；near 0.625 相同）；
  - Scribus：wd0.1 0.1922±0.0119 / exact 0.9589 / near 0.9333 vs Adam 0.180±0.004 / 0.998 / 1.0（**wd0.1 略逊**）；
  - Blender：wd0.1 0.0006±0.0002 vs Adam 0.0008±0.0002（均 exact/near 1.0，**wd0.1 略优**）；
  - GIMP：wd0.1 0.1867±0.0474 / exact 0.9384±0.003 / near **0.9014±0.0** / no_op recall 0.9 vs Adam 0.2235±0.0289 / 0.909±0.023 / 0.850±0.040 / 0.833（**wd0.1 明显更好且 near 完全稳定**）。
- **结论**：wd 0.1 复现了 GIMP/Blender 收益且 Inkscape 均值改善；Scribus 建议保留 Adam wd=0。多 seed 方差整体小（除 Inkscape x MAE）。
- 8 次训练 GPU 534.84s（8.91 分钟）；今日累计训练 48 次 51.5 分钟。

## 2. 边界

- 离线固定留出集；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M445`：四类别目标组成消融——near-only vs old-only 配对；8 次训练；0 采集）

- 预注册草案：四类别 expanded 配对/固定留出（评估始终用 expanded 配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 seed0 Adam lr3e-4 余弦 400 epochs batch32 clip5 GPU；训练配对分为 **near-only**（|target−x_before| ≤ near_thresh 的配对：orig-near + near offsets）与 **old-only**（|target−x_before| > near_thresh 的配对：orig-far + old offsets），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall；**判定 445-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_{nearonly,oldonly}_m445.pt` + `results/computer_use/m445_target_composition_ablation.json` + `M445_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M444：四类别 AdamW wd 0.1 多 seed 复现 **444-ok**（seed1/2 8 次训练 GPU 534.84s=8.91 分钟；Inkscape 2.7907±0.3668、Scribus 0.1922±0.0119、Blender 0.0006±0.0002、GIMP 0.1867±0.0474 exact 0.9384±0.003 near 0.9014±0.0；GIMP/Blender 优于 Adam，Scribus 略逊；0 采集）；下一步 M445 目标组成消融 near-only vs old-only |
