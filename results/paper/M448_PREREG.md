# M448 预注册（四类别 dense+AdamW wd 0.1 多 seed 复现——seed 1/2，8 次训练；0 采集）

> 日期：2026-12-22（今日训练 87.0/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~18 分钟 GPU）；墙钟 ≤30 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M447 显示 dense 配对 + AdamW wd 0.1 四类别全面最佳（GIMP holdout 完美 0.1254/1.0/1.0/no_op 1.0/1.0；Scribus 0.1110/1.0/1.0；Inkscape 2.0318；Blender 0.0003）。本步对 **dense+wd01** 做多 seed 复现（seed 1、seed 2；seed0 来自 M447），四类别 × 两 seed = 8 次训练，配对/留出/评估与 M446/M447 相同（dense 训练配对、expanded 留出评估），报告 seed0/1/2 mean±std。
> `moves:` M5-V 训练吞吐+稳健性：四类别 dense+AdamW wd 0.1 多 seed 复现（seed 1/2，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M446 dense 训练配对/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense 配对 + AdamW weight_decay=0.1，seed 1 与 seed 2（seed0 来自 M447），lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；报告每类别 seed0/1/2 逐值与 mean/std；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_dense_wd01_s{1,2}_m448.pt` + `results/computer_use/m448_dense_wd01_multiseed.json` + `M448_RESULTS.md`；**判定 448-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤30 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **448-ok**：seed1/2 × 4 类别 = 8 次训练全部完成，指标与 seed0 对照 mean/std 完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线多 seed 复现；0 live；0 采集；不重训 Florence。
