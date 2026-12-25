# M614 结果：M613 混合 live 收口 + 学习路线决策 **614-ok**——报告 §6.3.17 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-25（今日训练 9 次/120.73 分钟 cap 600；采集 9 cap null）　预注册：`M614_PREREG.md`（614-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.17：M613 混合 live 表（M609 triple-TTA 先验 + M565 反馈：≤1 键 18/20=0.90 同 M565/M576、≤0.5 键 17/20=0.85 同 M565、审计中位 0/max 3 px、≤1 px 19/20、初始键中位 1/合 182、轮数 32 vs 42、总键 371 vs 308（+20%）、570.1s；失败 task2/task16 8 轮振荡；对照 M611 纯前馈 5/20/297 键/455.8s）。结论：通用反馈闭环是成功主因，学习先验无净成功/效率增益；混合非纯学习策略；H' 学习策略目标未达成；41.1M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 留出零训练/零调参。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M613–M614 结论与路线决策：优先 A——扩大等变集成（M615：新训 seed3/4，与 seed0/1/2 组成 5×13.7M=68.5M 集成+翻转 TTA 离线评估）；若 A 无改善则 B/C/D。
- `GOAL_MILESTONES.md` v3.32；报告 changelog v3.59；判定 **614-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M615`：扩大等变集成——新训 2 个翻转增强种子 seed3/4 + 既有 seed0/1/2 组成 5×13.7M=68.5M 集成+翻转 TTA，GIMP 留出 20 任务离线评估；2 训练 ~35 分钟、0 采集）

- 预注册草案：实现 `m615_five_seed_flip_ensemble_policy.py`：同 M609 数据/协议（387 样本、seed0/Batch16/LR3e-4/400ep/MSE、在线水平翻转等变增强 p=0.5 标签取负；GIMP 留出零训练硬断言无 gimp）；新训 seed3、seed4（`policy_phase1_pixelshift_flip_m615_seed{3,4}.pt`），每种子 ~17-18 分钟（2 训练 ~35min，单 run ≤90min，总墙钟 ≤45min）；离线评估 GIMP 留出同 M609/M610 指标：5-seed TTA（seed0/1/2/3/4）视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp exact/hit±1/MAE，并报告各新种子单模型 plain/TTA 与 4/5-seed 组合（只读消融，不调参），对比 3-seed TTA 0.556 px/2.686 键/≤1 键 0.40/clamp MAE 1.90 与 pair 1+2 0.572 px；若 5-seed 改善则记录最优配置；**判定 615-ok = 两训练 + checkpoint + GIMP 留出全评估 + JSON/MD**；0 采集；不宣称 H' 已解。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-25 | v1.0 | M614：M613 混合 live 收口 + 学习路线决策 **614-ok**（报告 §6.3.17 + M486 §8 + GOAL v3.32 + changelog v3.59；只读；0 训练/0 采集） |
