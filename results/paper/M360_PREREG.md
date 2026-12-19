# M360 预注册：像素策略 v5 离线训练——canonical + 11 个真实多 extent 中心（E1–E3 + E5–E11 = 292 样本）；留出 E4 与 E12 两个 extent 验证

> 日期：2026-12-20（今日训练预算 1.0/600 分钟；采集 2/2 已满；本步 **0 采集、训练计 1.0 分钟**）；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：`M358` v4 仅用 E1–E3 三个训练中心 → 留出 E4 log MAE 0.2748、log 头 dose hit±2 0.16 → fail_no_signal；`M359` 新增 8 个真实中心（E5–E12，40 张）。本步用 **M357 E1–E3 + M359 E5–E11**（共 11 个真实多 extent 中心）训练 v5，留出 **E4 与 E12 两个整个 extent** 验证；只用真实数据、无合成增广。
> `moves:` M5-V1 主场景：用 11 个真实中心训练 v5 修复 v4 留出 extent 泛化失败；检验留出两个 extent 是否达 learnable。
> `expected_delta:` 训练样本：canonical train 24 tasks/42 步 + E1–E3（15 图×5 targets=75）+ E5–E11（35 图×5 targets=175）=**292 样本**；留出：canonical val 12 步 + E4（5 图×5=25 组合）+ E12（5 图×5=25 组合）；127,984 参数 CNN（log 回归 + 15 类 dose 头；epochs 120；batch 32）；指标：canonical log MAE、E4/E12 log MAE 与 log 头/cls 头 dose hit±2（vs oracle）；**learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E12 log MAE ≤0.10 且两者 log 头 hit±2 ≥0.70；partial = 两留出 extent log MAE 均 ≤0.15 或 hit±2 ≥0.40；fail 其他**；0 采集、训练 ≤1.0 分钟；保存 `policy_v5.pt`+JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 sprint1 + sprint_multi_extent + sprint_multi_extent2 真实数据；固定留出整个 extent E4/E12 与 epochs=120，不用 held-out 调参；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- Canonical：sprint1 54 步；train 24 tasks/42 步（task_idx%5!=0），val 6 tasks/12 步（同前）。
- Multi-extent 真实数据：
  - 训练 extents：M357 的 E1/E2/E3（15 图）+ M359 的 E5/E6/E7/E8/E9/E10/E11（35 图）=**50 图**；每图 ×5 target factors [0.78,0.82,0.88,0.92,0.97]（dose=clamp(round((log_scale−ln(f))/ln(1.00833)),1,15)）→ 250 样本；加 canonical 42 = **292 样本**；
  - 留出 extents：**E4**（M357，5 图×5 targets=25）与 **E12**（M359，5 图×5=25）；训练/调参不使用。
- 输入 196×124 RGB + target factor；标签 log_scale（实际 scale 对 canonical base 的 log）与 15 类 dose。

## 2. 模型与训练
- 同量级 CNN（127,984 参数 ≤10^8）：4 conv + pool(4×4) + FC64 + log 回归 + 15 类 dose 头；seed 0；Adam 1e-3；epochs=120；batch=32；GPU；记录秒/参数。

## 3. 离线评测
- Canonical val 12 步：log MAE、log 头/cls 头 dose hit±1/±2/MAE（vs 原动作）；
- 留出 E4 与 E12：各 5 图×5 targets=25 组合：log MAE（5 图预测 log vs 实际 log，按 combo 平均）、log 头/cls 头 dose hit±1/±2/MAE（vs oracle dose 由真 log_scale 与 target factor 算）；
- 判定锁定：**learnable** = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E12 log MAE ≤0.10 且 E4/E12 log 头 hit±2 均 ≥0.70；**partial** = E4/E12 两者 log MAE 均 ≤0.15 或任一 hit±2 ≥0.40；**fail/no-signal** 其他。

## 4. 边界
- 离线留出 2 个 extent（各 5 图/25 组合）；真实训练数据 292 样本覆盖 11 个中心；0 采集；未 live 验证（下一步 M361 live 在留出/新中心上评测）；不宣称跨 extent 已成立；不重训 Florence。
