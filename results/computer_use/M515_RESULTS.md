# M515 结果：报告关键数字 ↔ 结果 JSON 只读自动交叉审计 **515-audit-ok**——54/54 核对项全部一致；0 训练/0 采集/0 推理

> 日期：2026-12-23（今日训练 6.78/600 分钟；采集 3 cap null）　预注册：`M515_PREREG.md`（515-audit-ok = 所有核对项与 JSON 值一致且 check_status_numbers 通过）
> 成本：**0 训练、0 采集、0 推理**（只读 JSON/checkpoint 元数据；墙钟 <2s）。

---

## 1. 结果（`experiments/paper/m515_claim_number_audit.py`；从既有 JSON/checkpoint state_dict 元数据直接重算核对 54 项）

| 类别 | 核对项（期望 = 实际） |
|---|---|
| best live 10/10 | M454 GIMP、M455 Scribus、M457 Blender、M458 Inkscape 各 n=10/success=10 ✅ |
| M498 扩样 | 四类合计 n=80、success=78（Scribus 18/20）✅ |
| M507 修复复测 | success 20/20、n 20、total_steps 30、verdict strong ✅ |
| VLM 基线 | M488 exact 0.0625/hit1 0.125/MAE 13.0；M490 exact 0.0625/MAE 14.5625；M500 exact 0.0625/hit1 0.1875/MAE 12.375 ✅ |
| 成本 | M460 GPU 中位 0.3794–0.4853ms、四策略 params 全 127,009；M492 best 每任务 12.92–41.85s ✅ |
| Scribus 修复对照 | M506 right_gt203 新 exact 1.0、旧 exact 0.2667、旧 x_MAE 6.601、新 x_MAE 0.022、原留出 exact 1.0 ✅ |
| M505 采集 | n_valid 15、n_steps 22、x_before>203 步数 15 ✅ |
| 检查点参数 | 5 个检查点（Inkscape m451 bs32、Scribus old m451 bs64、Blender m447、GIMP m450 s2、Scribus m506）state_dict 参数量与 meta params 均 127,009 ✅ |
| 报告文本 | M5_REAL_GUI_REPORT 含 127,009 / 120/120 / 0.0625 / 12.375 / 12.92 / 41.85 / 6.601 / 0.267 ✅ |

- **判定 515-audit-ok**：54/54 检查通过、failed []；JSON：`results/computer_use/m515_claim_number_audit.json`。
- 结论：报告核心数字与底层 JSON/checkpoint 元数据完全一致，未发现转录不一致；`check_status_numbers` 通过。

## 2. 边界

- 只读数字交叉审计（不重跑实验/不推理）；核对覆盖报告核心断言而非全部数字；0 训练/0 采集。

## 3. 下一步（`M516`：审计后只读健康检查与状态同步；0 训练/0 采集）

- 预注册草案：写/跑 m516 只读健康检查（QGIS canonical、残留进程、unpushed、预算、证据文件 M454–M515）；写 M516_RESULTS；**判定 516-health-ok**；0 训练/0 采集。

## 4. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-23 | v1.0 | M515：报告关键数字 ↔ JSON 只读审计 **515-audit-ok**（54/54 一致；0 训练/0 采集/0 推理） |
