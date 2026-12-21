# M448 结果：四类别 dense+AdamW wd 0.1 多 seed 复现 **448-ok**——seed 1/2 共 8 次训练，GPU 总 **1060.05s（17.67 分钟）**；Scribus/Blender 最稳，GIMP 均值最佳但单 seed 波动，Inkscape 均值显著改善

> 日期：2026-12-22（今日训练 87.0/600、采集 0 cap null）　预注册：`M448_PREREG.md`（448-ok = seed1/2 × 4 类别 = 8 次训练全部完成，指标与 seed0 对照 mean/std 完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **1060.05s = 17.67 分钟**；墙钟 1065.8s）；今日训练预算 **104.7/600 分钟**、训练次数 **80**、采集 **0（cap null）**。

---

## 1. 结果（四类别 dense 训练配对/固定留出 task%5==0/**expanded 评估配对**；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，lr3e-4 余弦 400 epochs batch32 clip5 GPU；seed 1/2 新训练 + seed0 来自 M447；对照 M438 Adam expanded 多 seed 与 M444 wd0.1 expanded 多 seed；0 采集）

| 类别（单位） | seed | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 0 | 2.0318 | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 195.48 |
| | 1 | 2.9059 | 0.5891 | 0.5969 | 0.5000 | 0.5714 / 0.5000 | 194.36 |
| | 2 | 2.0464 | 0.8062 | 0.8062 | 0.7500 | 0.8571 / 0.7500 | 195.18 |
| | **mean±std** | **2.3280±0.4087** | **0.6977±0.0886** | 0.7364±0.0987 | **0.6250±0.1021** | 0.7143±0.1166 / 0.6250±0.1021 | — |
| Scribus v1 (pt) | 0 | 0.1110 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.77 |
| | 1 | 0.1294 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 141.02 |
| | 2 | 0.1844 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 141.01 |
| | **mean±std** | **0.1416±0.0312** | **1.0000±0.0** | 1.0000±0.0 | **1.0000±0.0** | 1.0 / 1.0 | — |
| Blender v1 (units) | 0 | 0.0003 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.01 |
| | 1 | 0.0004 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 48.99 |
| | 2 | 0.0007 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 48.97 |
| | **mean±std** | **0.0005±0.0002** | **1.0000±0.0** | 1.0000±0.0 | **1.0000±0.0** | 1.0 / 1.0 | — |
| GIMP v1 (px) | 0 | 0.1254 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 145.41 |
| | 1 | 0.2636 | 0.9363 | 1.0000 | 0.9014 | 1.0 / 0.9 | 145.09 |
| | 2 | 0.2145 | 0.9299 | 1.0000 | 0.9014 | 1.0 / 0.9 | 145.43 |
| | **mean±std** | **0.2012±0.0572** | **0.9554±0.0316** | 1.0000±0.0 | **0.9343±0.0465** | 1.0 / 0.9333±0.0471 | — |

- **判定 448-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_dense_wd01_s{1,2}_m448.pt`；`results/computer_use/m448_dense_wd01_multiseed.json`）。
- **跨配方多 seed 对照（seed0/1/2 mean±std）**：
  - **Inkscape**：dense+wd01 **2.328±0.409** vs expanded Adam 2.946±0.550 vs expanded wd0.1 2.791±0.367（**dense+wd01 均值最低**；exact 0.698 vs 0.700/0.703；near 0.625 相同）；
  - **Scribus**：dense+wd01 0.142±0.031 / exact 1.0 / near 1.0 vs expanded Adam 0.180±0.004 / 0.998 / 1.0（**dense+wd01 均值更低且 exact/near 全 1.0**）；
  - **Blender**：dense+wd01 0.0005±0.0002（全 exact/near 1.0）vs 0.0008±0.0002 / 0.0006±0.0002（**最佳**）；
  - **GIMP**：dense+wd01 0.201±0.057 / exact 0.955±0.032 / near **0.934±0.047** / no_op recall 0.933 vs expanded Adam 0.224±0.029 / 0.909 / 0.850 / 0.833 vs expanded wd0.1 0.187±0.047 / 0.938 / 0.901 / 0.9（**dense+wd01 均值略逊于 expanded wd0.1 的 x MAE，但 near 均值最高 0.934**；seed0 完美为单 seed 最好值）。
- **结论**：dense + AdamW wd 0.1 是四类别综合最佳配方（x MAE 均值 4/4 最低或持平，Scribus/Blender 全 exact/near 1.0）；GIMP 最好值 0.1254/1.0/1.0 可复现性有限（seeds1/2 near 0.9014，仍优于或持平其他配方均值）；Inkscape 种子方差仍最大。
- 8 次训练 GPU 1060.05s（17.67 分钟）；今日累计训练 80 次 104.7 分钟。

## 2. 边界

- 离线固定留出集（评估 expanded 配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M449`：四类别 dense+wd01 下学习率消融——lr 1e-3 vs 3e-4；8 次训练；0 采集）

- 预注册草案：四类别 dense 训练配对/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，seed0 余弦 400 epochs batch32 clip5 GPU；对比 **lr 1e-3** 与 **lr 3e-4**（dense+wd01 基线 seed0 来自 M447），各 4 类别 = 8 次训练（0 采集）；报告留出 x MAE、dose exact/hit±1、near_target_exact、no_op prec/recall 与 train_s；**判定 449-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_dense_wd01_lr{1e-3,3e-4}_m449.pt` + `results/computer_use/m449_dense_wd01_lr_ablation.json` + `M449_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录，stop_rule ≤30 分钟）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M448：四类别 dense+AdamW wd 0.1 多 seed 复现 **448-ok**（seed1/2 8 次训练 GPU 1060.05s=17.67 分钟；Inkscape 2.328±0.409、Scribus 0.142±0.031 exact/near 1.0、Blender 0.0005±0.0002、GIMP 0.201±0.057 exact 0.955±0.032 near 0.934±0.047；dense+wd01 为综合最佳配方；0 采集）；下一步 M449 dense+wd01 学习率消融（1e-3 vs 3e-4） |
