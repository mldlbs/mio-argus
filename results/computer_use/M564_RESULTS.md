# M564 结果：尺度不变通用成功判据 + 稳健多键探测协议设计 **564-ok**——判据 `≤1.0×px_per_key_norm`（≤1 键，跨应用尺度不变）；k=5→10 稳健探测协议；M562 回顾严格 ≤1 键仅 **2/20=0.10**、≤0.5 键 1/20=0.05（原 tol=0.004 为 20/20）；只读，0 训练/0 采集/0 推理

> 日期：2026-12-24（今日训练 6.36/600 分钟；采集 4 cap null）　预注册：`M564_PREREG.md`（564-ok = 判据/协议写入 + M562 重评统计 + check_status_numbers 通过）
> 成本：**0 训练、0 采集、0 推理**（只读 JSON/统计 + 设计）。

---

## 1. 设计结果（`experiments/computer_use/m564_strict_metric_redesign.py`；产物 `results/computer_use/m564_strict_metric_redesign.json`）

- **尺度不变通用成功判据**：`success = |c_cur − c_tgt| ≤ 1.0 × px_per_key_norm`，其中 `px_per_key_norm = measured_px_per_key / 392`（由通用像素探测测得，不依赖应用标签/每应用 oracle）。等价于**≤1 键**，对 GIMP/Scribus/Inkscape/Blender 不同 px/key 尺度不变（替代 M562 固定图像 tol=0.004，后者键当量 7.4/5.3/1.4/0.44 不等）；更严格版本 `≤0.5×px_per_key_norm`（≤0.5 键）一并报告。
- **稳健多键探测协议**：向目标方向按 **k=5** 键 → 截图 → 冻结 M550 检测器测位移 `d5`；若 `d5<0.6` 图像像素再按 5 键（累计 10 键）测 `d10` 取 `px_per_key=d10/10`，否则 `d5/5`；两次位移一致性校验（可用时 `|d10−2d5|≤max(0.3·2d5,0.4)`，否则标 probe_unstable 重试一次）；探测后按 `remaining=round((c_tgt−c_cur)*392/px_per_key)` 每轮 ≤15 键循环，最多 8 轮；成功只用通用检测器+尺度不变判据；无 headless oracle 反馈；GIMP 留出仅评估不调参。
- **M562 回顾性重评**（M562 审计 XCF 最终误差 px；GIMP 1 键=1 px 原生）：
  - 审计误差：中位 5.5 px、均值 4.95、范围 0–8 px；
  - 原 M562 固定 tol=0.004 判据：20/20 = 1.00（非尺度不变）；
  - **尺度不变 ≤1 键判据：2/20 = 0.10**（task1 err1、task9 err0）；
  - 更严格 ≤0.5 键：1/20 = 0.05（仅 task9 err0）。
- 判定 **564-ok**：判据/协议 + M562 回顾统计写入 JSON/MD；`check_status_numbers` 通过。

## 2. 边界

- 只读统计/设计；0 训练/0 采集/0 推理；GIMP 审计标签仅回顾评分不调参；手工视觉伺服非学习策略；≤1 键判据允许 1 键误差非精确 0；live 复测需 M565 单独预注册；不宣称 H' 或任意界面已解。

## 3. 下一步（`M565`：M564 判据/稳健探测 live 复测——GIMP 留出 20 任务；0 训练/0 采集；≤30 分钟）

- 预注册草案：适配 m562 为 `m565_gimp_robust_visual_servoing_live.py`：fresh XCF 20 任务；反馈环仅截图 + 冻结 M550 检测器；按 M564 协议：k=5 探测（必要时 k=10）→ px_per_key → 尺度不变成功判据 `|c_cur−c_tgt| ≤ 1.0*px_per_key/392`（同时报告 ≤0.5×）；循环 ≤15 键/轮最多 8 轮；不使用 headless XCF read 作反馈（仅结束审计 x/target）；记录 success/20（尺度不变判据）、≤0.5 键、审计误差、probe px_per_key/稳定性、轮数、耗时、残留/QGIS canonical；**判定 565-live-ok = 20 任务全部执行并保存 JSON**；kill criteria：若 live 成功 <10/20 或 probe_unstable>30% 记录边界，不 GIMP 调参；随后 M566 收口与对照。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | M564：尺度不变成功判据 + k=5/10 稳健探测协议设计 **564-ok**（≤1×px_per_key_norm；M562 回顾严格 ≤1 键 2/20、≤0.5 键 1/20，原 tol 20/20；只读；0 训练/0 采集/0 推理） |
