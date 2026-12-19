# M358 预注册：像素策略 v4 离线训练——canonical 截图 + M357 真实多 extent 广角数据（按 extent 留出）

> 日期：2026-12-19 准备（执行在 M357 采集完成后）：0 采集、训练计 1.0 分钟；GPU RTX 3060；墙钟 ≤10 分钟
> 背景：合成增广路线已停（M354 v2 5/10、M356 v3 6/10；地理相关 pred_log 偏差）；`M357` 将采集 4 extents×5 zooms=20 张真实多 extent 广角画布 PNG（含 manifest actual_scale/log_scale）。本步用 **真实多 extent 数据 + 现有 canonical 54 样本** 训练像素策略 v4，按 **extent 留出**（留出 E4 作为离线验证，不参与训练/调参），检验跨真实视野泛化离线信号，随后 M359 live 评测。
> `moves:` M5-V1 像素策略训练：用真实多 extent 广角数据修复 v2/v3 跨视野尺度偏差（D pred_log err −0.09），训练 v4。
> `expected_delta:` 数据：canonical train 42 步（24 tasks）+ 多 extent 训练 extents（E1–E3 各 5 档=15 张，每张配 5 个 target factors=75 样本）→ 117 训练样本；验证：canonical held-out 6 tasks/12 真步 + 留出 extent **E4** 5 张真实截图（配 5 target factors=25 组合）；指标：canonical log MAE、E4 log MAE、E4 组合 dose hit±2（log 头/分类头）、E4 配 target 0.78–0.97 的模拟；**learnable = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E4 dose hit±2（log 头）≥0.70；partial = E4 log MAE ≤0.15 或 hit±2 ≥0.40；fail 其他**；0 采集、训练 ≤1.0 分钟；保存 `policy_v4.pt` + JSON。
> `stop_rule:` 一次离线训练 ≤10 分钟（计 1.0 训练分钟）；0 采集；仅用 `artifacts/computer_use/m5v/sprint1/` 与 `sprint_multi_extent/` 数据；固定按 extent 留出 E4，不用 held-out 调参；固定 epochs=120；保存结果/检查点；记录实际；不重训 Florence。

## 1. 数据与划分
- Canonical：sprint1 manifest 30 tasks/54 步（真实截图 + 原始动作/scale）；train 24 tasks（42 步），held-out 6 tasks（12 步，同 M348/M349 划分 task_idx%5==0）。
- Multi-extent：sprint_multi_extent manifest 20 张（E1–E4 各 5 档，含 actual_scale/log_scale）；**留出 E4 全部 5 张用于验证**（不训练）；E1–E3 15 张用于训练。
- 训练样本：canonical 42 步（target=factor，dose=原动作）；multi-extent E1–E3 每张 ×5 target factors [0.78,0.82,0.88,0.92,0.97]，dose = clamp(round((log_scale − ln(target))/ln(1.00833)),1,15)；总 42+75=117；可加少量平移增广（可选，若加仅训练，N_AUG=2 含原图+±8%平移）——本预注册固定：**不加合成增广**，只用真实图。
- 输入：196×124 RGB + target factor 标量（multi-extent 样本 target 取对应 factor；canonical 取 task factor）。

## 2. 模型与训练
- 同量级 CNN（127,984 参数 ≤10^8）：4 conv + pool(4×4) + FC64 + log 回归 + 15 类 dose 头；seed 0；Adam 1e-3；epochs=120；batch=32；GPU；记录秒/参数量。

## 3. 离线评测
- Canonical held-out 12 步：log-scale MAE、dose 指标、代理闭环（同 M349）。
- 留出 extent E4（5 张真实广角截图 ×5 target factors=25 组合）：log-scale MAE（5 张图 vs 真 log_scale）；由 log 头公式 `dose=clamp(round((pred_log−ln(target))/ln(1.00833)),1,15)` 与真实 `target` 比较：定义 **"E4 dose 命中"** 为预测 dose 与“理想 oracle dose（真 log_scale 代入公式）”差 ≤2；记录 hit±2/MAE；分类头同样记录；不定义代理闭环（无轨迹）。
- 判定锁定：**learnable** = canonical log MAE ≤0.10 且 E4 log MAE ≤0.10 且 E4 hit±2（log 头）≥0.70；**partial** = E4 log MAE ≤0.15 或 hit±2 ≥0.40；**fail/no-signal** 其他。

## 4. 边界
- E4 仅 5 张图/25 组合，离线；0 采集；live 评测在 M359 用保留新 extent/targets 验证；不宣称跨 extent 已成立；不重训 Florence。
