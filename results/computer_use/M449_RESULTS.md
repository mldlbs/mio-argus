# M449 结果：四类别 dense+wd01 下学习率消融 **449-ok**——lr 1e-3 vs 3e-4；GPU 总 **1059.48s（17.66 分钟）**；3e-4 对 Inkscape/Scribus 最优，1e-3 对 GIMP 完美（0.1172/1.0/1.0），Blender 均 1.0

> 日期：2026-12-22（今日训练 104.7/600、采集 0 cap null）　预注册：`M449_PREREG.md`（449-ok = 4 类别 × 2 lr = 8 次训练全部完成，指标完整保存；partial 部分完成；fail 无法完成/数据缺失）
> 成本：**0 采集、8 次训练**（GPU 总 **1059.48s = 17.66 分钟**；墙钟 1065.3s）；今日训练预算 **122.4/600 分钟**、训练次数 **88**、采集 **0（cap null）**。

---

## 1. 结果（四类别 dense 训练配对/固定留出 task%5==0/**expanded 评估配对**；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，AdamW wd=0.1，seed0 余弦 400 epochs batch32 clip5 GPU；lr 1e-3/3e-4 同配方重训，3e-4 另列 M447 参考；0 采集）

| 类别（单位） | lr | x MAE | dose exact | hit±1 | near_target_exact | no_op prec/rec | train_s |
|---|---:|---:|---:|---:|---:|---|---:|
| Inkscape v7 (svg_units) | 1e-3 | 3.1499 | 0.5969 | 0.8062 | 0.5000 | 0.5714 / 0.5000 | 194.40 |
| | **3e-4** | **1.9956** | **0.6977** | 0.8062 | **0.6250** | 0.7143 / 0.6250 | 195.38 |
| | (M447 3e-4 ref) | 2.0318 | 0.6977 | 0.8062 | 0.6250 | 0.7143 / 0.6250 | 195.48 |
| Scribus v1 (pt) | 1e-3 | 0.1345 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 141.01 |
| | **3e-4** | **0.1098** | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 141.04 |
| | (M447 ref) | 0.1110 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 140.77 |
| Blender v1 (units) | 1e-3 | 0.0009 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 48.90 |
| | 3e-4 | 0.0010 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.03 |
| | (M447 ref) | 0.0003 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 49.01 |
| GIMP v1 (px) | **1e-3** | **0.1172** | **1.0000** | 1.0000 | **1.0000** | **1.0 / 1.0** | 144.71 |
| | 3e-4 | 0.1791 | 0.8790 | 1.0000 | 0.8028 | 1.0 / 0.8 | 145.01 |
| | (M447 ref) | 0.1254 | 1.0000 | 1.0000 | 1.0000 | 1.0 / 1.0 | 145.41 |

- **判定 449-ok**：8 次训练全部完成，指标与检查点保存（`sprint_m437_ablation/{cat}_dense_wd01_lr{1e-3,3e-4}_m449.pt`；`results/computer_use/m449_dense_wd01_lr_ablation.json`）。
- **结论**：
  - **lr 3e-4 对 Inkscape（1.9956，迄今最低）与 Scribus（0.1098，exact/near 1.0）最优**；lr 1e-3 使 Inkscape 明显变差（3.1499/0.5969/0.5）；
  - **lr 1e-3 对 GIMP 最优且 holdout 完美**（0.1172/1.0/1.0/no_op 1.0/1.0，优于 M447 lr3e-4 的 0.1254/1.0/1.0）；
  - **Blender 两 lr 均 exact/near 1.0**（lr3e-4 0.0010 vs 1e-3 0.0009，M447 ref 0.0003）；
  - **重训方差提示**：GIMP dense+wd01 lr3e-4 同 seed0 在 M447 为 0.1254/1.0/1.0、本步为 0.1791/0.879/0.8028（CUDA 非确定性在收敛点附近影响明显）；因此 GIMP 推荐 lr 1e-3（本步完美），其余类别 lr 3e-4。
- 8 次训练 GPU 1059.48s（17.66 分钟）；今日累计训练 88 次 122.4 分钟。

## 2. 边界

- 离线固定留出集（评估 expanded 配对）；0 live/0 采集；不重训 Florence。

## 3. 下一步（`M450`：四类别各自最佳配方多 seed 复现——seed 1/2，8 次训练；0 采集）

- 预注册草案：四类别 dense 训练配对/固定留出/expanded 评估；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW wd=0.1，**每类别最佳 lr**（Inkscape 3e-4、Scribus 3e-4、Blender 3e-4、GIMP 1e-3），seed 1 与 seed 2（seed0 来自 M447/M449），余弦 400 epochs batch32 clip5 GPU；各 4 类别 = 8 次训练（0 采集）；报告每类别 seed0/1/2 的 x MAE、dose exact/hit±1、near_target_exact、no_op 的 mean±std 与逐 seed 值；**判定 450-ok = 8 次训练完成且指标保存**；保存检查点 `sprint_m437_ablation/{cat}_dense_wd01_bestlr_s{1,2}_m450.pt` + `results/computer_use/m450_best_recipe_multiseed.json` + `M450_RESULTS.md`；训练计 8 次（实际 GPU 总秒数记录，stop_rule ≤30 分钟）。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-22 | v1.0 | M449：四类别 dense+wd01 下学习率消融 **449-ok**（lr 1e-3 vs 3e-4，8 次训练 GPU 1059.48s=17.66 分钟；3e-4 最优 Inkscape 1.9956 最低、Scribus 0.1098/1.0/1.0；1e-3 最优 GIMP 0.1172/1.0/1.0 完美；Blender 均 1.0；0 采集）；下一步 M450 各类别最佳配方多 seed 复现 |
