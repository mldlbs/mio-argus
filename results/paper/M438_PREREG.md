# M438 预注册（四类别 single-head 多 seed 训练复现——seed 1/2，8 次训练；0 采集）

> 日期：2026-12-21（今日训练 13.6/600 分钟；采集 4、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~10–12 分钟）；墙钟 ≤20 分钟；防抖动 `last_run` <20 分钟 → 本轮仅准备预注册+脚本，下一轮执行）
> 背景：M437 批量消融显示 single-head（127,009 参数）在 3/4 类别占优（GIMP 规则下 dual 的 near/no_op 略优但 single x MAE/hit1 更好）；用户要求提高训练量。本步在相同四类别固定留出集与配对配方下，对 single-head 补跑 **seed 1、seed 2**（各 4 类别 = 8 次训练），与 seed0（M437）一起报告 mean±std 与逐 seed 值，量化 seed 方差。
> `moves:` M5-V 训练吞吐+稳健性：四类别 single-head 多 seed 复现（seed1/2，8 次训练）。
> `expected_delta:` 对四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；与 M437 相同 manifest/配对/固定留出 task%5==0）：`PixelPolicyInkscapeXOnly` 127,009 参数、loss 1000·MSE(x/x_norm)、lr3e-4 余弦 400 epochs batch32 grad clip5 GPU，分别以 **seed 1、seed 2** 训练（每 seed 4 类别 = 8 次训练；0 采集；只用既有真实 PNG）；在固定留出集评测 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall；与 M437 seed0 single 合并报告每类别 seed0/1/2 逐值与 mean/std；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_single_s{seed}_m438.pt` + `results/computer_use/m438_multi_seed_single.json` + `M438_RESULTS.md`；**判定 438-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 本轮仅准备/编译脚本（0 训练/0 采集）；执行时一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **438-ok**：seed1/2 × 4 类别 = 8 次训练全部完成，指标与 seed0 对照 mean/std 完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线多 seed 复现；0 live；0 采集；不重训 Florence。
