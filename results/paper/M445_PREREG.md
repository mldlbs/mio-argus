# M445 预注册（四类别目标组成消融——near-only vs old-only 配对；8 次训练；0 采集）

> 日期：2026-12-22（今日训练 51.5/600 分钟；采集 0、cap null；本步 **0 采集、8 次训练**（实际 GPU 时长记录，预计 ~8–10 分钟）；墙钟 ≤20 分钟）
> 背景：M439 已证明 expanded（orig+old+near）配对在 4/4 类别优于 orig-only；Sprint 3 数据引擎强调 near-target 监督。本步把 expanded 配对拆分为 **near-only**（|target−x_before| ≤ near_thresh：orig-near + near offsets）与 **old-only**（|target−x_before| > near_thresh：orig-far + old offsets），四类别 × 两组成 = 8 次训练，固定留出集/评估均用 expanded 配对（与 M437/M439 相同，保证可比）。
> `moves:` M5-V 数据引擎验证：四类别目标组成消融（near-only vs old-only，8 次训练）。
> `expected_delta:` 四类别（Inkscape v7、Scribus v1、Blender v1、GIMP v1；同 M437 manifest/固定留出 task%5==0/expanded 评估配对）；single-head `PixelPolicyInkscapeXOnly` 127,009 参数 loss 1000·MSE(x/x_norm)，seed0，Adam lr3e-4 余弦 400 epochs batch32 grad clip5 GPU；训练配对：**nearonly**（|target−x_before| ≤ near_thresh）vs **oldonly**（|target−x_before| > near_thresh），各 4 类别 = 8 次训练（0 采集；只用既有真实 PNG）；留出评估 x MAE（原生单位）、dose exact/hit±1、near_target_exact、no_op precision/recall 与 train_s；保存检查点 `artifacts/computer_use/m5v/sprint_m437_ablation/{cat}_{nearonly,oldonly}_m445.pt` + `results/computer_use/m445_target_composition_ablation.json` + `M445_RESULTS.md`；**判定 445-ok = 8 次训练全部完成且指标完整保存**；训练计 8 次（实际 GPU 总秒数记录）。
> `stop_rule:` 一次批量训练 ≤20 分钟（单次 ≤90 分钟），0 采集；只用既有真实 PNG（无合成图像）；固定留出 task%5==0；保存检查点/结果；记录实际；不重训 Florence。

## 1. 判定（锁定）
- **445-ok**：4 类别 × 2 组成 = 8 次训练全部完成，指标完整保存；
- **partial**：部分完成；**fail**：无法完成/数据缺失。

## 2. 边界
- 离线目标组成消融；0 live；0 采集；不重训 Florence。
