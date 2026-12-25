# M616 结果：M615 路线 A 收口 **616-ok**——报告 §6.3.18 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 2/3 次（周六非工作日）、22.99 分钟 cap 600；采集 0 cap null）　预注册：`M616_PREREG.md`（616-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.18：M615 路线 A（新训 flip 等变 seed3/4 + 既有 seed0/1/2 = 5×13.7M=68.5M）GIMP 留出表：主配置 five 01234 TTA 视觉 0.388 px/键当量 1.894/≤1 键 0.35/clamp hit±1 0.70/clamp MAE 1.35（vs triple 0.556/2.686/0.40/0.55/1.90；连续误差 −30%、≤1 键略降）；seed 方差大（seed3 TTA 0.243 px/≤1 键 0.50/MAE 0.70；seed4 TTA 0.999 px；quad 1234 TTA 0.294 px/≤1 键 0.40/MAE 0.95）；post-hoc GIMP 观察不用于选模型；训练应用 five TTA 0.179–0.932 px；仍远低于 M565 手工 18/20=0.90；68.5M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M615–M616 路线 A 结论/下一步（M617 预注册 live 纯前馈验证主配置 five TTA；若仍弱则预训练骨干/新任务族/边界）。
- `GOAL_MILESTONES.md` v3.34；报告 changelog v3.61；判定 **616-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M617`：live 纯前馈验证主配置 five 01234 TTA——GIMP 留出 20 任务；通用 k=5/10 探测 + 一次性预测按键 + 尺度不变 ≤1 键判据/审计；0 训练/0 采集；~8 分钟 live）

- 预注册草案：`m617_gimp_five_seed_ensemble_live.py`（基于 m611，加载 5 个 checkpoint：M574 seed0 + m609 seed1/2 + m615 seed3/4；每任务同 M611：初始截图 + target_template → 冻结 M550 检测器 → 通用 k=5/10 探测 px_per_key → 5 模型 flip TTA 平均预测 → 一次性按 clamp(±30) 键 → Ctrl+S → 截图；纯前馈无多轮修正；成功判据尺度不变 ≤1 键（同时报 ≤0.5 键）；headless XCF read 仅结束审计；记录 success/20、审计误差中位/max、px_per_key、pred_keys/总键、耗时、残留/QGIS；对照 M611 triple-TTA live 5/20、审计中位 3 px、297 键、455.8s 与离线 five 7/20=0.35；**判定 617-live-ok = 20 任务执行并保存 JSON/MD**；kill criteria：成功 <5/20 记录边界；0 训练/0 采集；GIMP eval-only 不调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M616：M615 路线 A 收口 **616-ok**（报告 §6.3.18 + M486 §8 + GOAL v3.34 + changelog v3.61；只读；0 训练/0 采集） |
