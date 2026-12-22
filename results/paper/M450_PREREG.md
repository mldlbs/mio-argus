# M450 预注册（四类别各自最佳配方多 seed 复现——seed 1/2，8 次训练；0 采集）

> 日期：2026-12-22（今日训练 122.4/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~18 分钟 GPU）；墙钟 ≤30 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M446–M449 逐步确定综合最佳配方：dense 偏移配对 + AdamW wd 0.1 + 每类别最佳 lr（Inkscape 3e-4 1.9956、Scribus 3e-4 0.1098、Blender 3e-4、GIMP 1e-3 0.1172 完美）。本步对该**每类别最佳配方**做多 seed 复现（seed 1、seed 2；seed0 来自 M449），四类别 × 两 seed = 8 次训练，配对/留出/评估与 M446–M449 相同（dense 训练配对、expanded 留出评估），报告 seed0/1/2 mean±std。
> `moves:` M5-V 最终配方验证：四类别各自最佳 dense+wd0.1+lr 配方多 seed 复现（seed 1/2，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7 lr3e-4、Scribus v1 lr3e-4、Blender v1 lr3e-4、GIMP v1 lr1e-3；同 M446 dense 训练配对/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，dense + AdamW weight_decay=0.1 + 每类别最佳 lr，seed 1 与 seed 2（seed0 来自 M449），余弦 400 epochs batch32 grad clip5 GPU；各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；报告每类别 seed0/1/2 逐值与 mean/std；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_dense_wd01_bestlr_s{1,2}_m450.pt` + `results/computer_use/m450_best_recipe_multiseed.json` + `M450_RESULTS.md`；**判定 450-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤30 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **450-ok**：seed1/2 × 4 类别 = 8 次训练全部完成，指标与 seed0 对照 mean/std 完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线多 seed 复现；0 live；0 采集；不重训 Florence。
