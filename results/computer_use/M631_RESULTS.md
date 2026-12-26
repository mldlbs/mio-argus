# M631 结果：M630 独立任务集 live 泛化收口 + 路线决策 **631-ok**——报告 §6.3.25 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null）　预注册：`M631_PREREG.md`（631-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.25：M630 独立 seed61 任务规格 fresh XCF five_12345 两轮纯学习 live 表（≤1 键 11/20=0.55 任务 5/6/7/10/11/13/14/15/18/19/20、排除检测不可判 task1 为 11/19=0.579、≤0.5 键 10/20=0.50、审计中位 1.0/max 3.0 px、≤1 px 13/20、Pass2 9/20、总键 280、449.5s；对照 M626 seed60 规格 12/20/11/20/中位 1/max 2 px/13/20/Pass2 13/20/275 键/470.5s；两套独立任务集合计 23/40=0.575；失败机制 1–3 键边界饱和 + task1 检测不可判；仍低 M565 18/20=0.90）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M630–M631 结论/下一步：今日训练额度 3/3 已满；M632 预注册采集 GIMP seed62 评估专用留出 20 任务（fresh 独立任务规格、eval-only、0 训练 1 采集 ~18 分钟），随后 M633 冻结离线评估 + M634 seed62 规格 live 两轮复现；次日训练额度再考虑 seed6/7 集成（≤95.9M <1e8）或记录边界等待预训练骨干/新任务族。
- `GOAL_MILESTONES.md` v3.49；报告 changelog v3.76；判定 **631-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M632`：GIMP seed62 评估专用留出采集——20 任务 eval-only、fresh 独立任务规格；1 次采集 ~18 分钟、0 训练）

- 预注册草案：`experiments/computer_use/m632_gimp_seed62_eval_collect.py`（基于 m623，仅改 SEED=61→62、OUT `m632_gimp_seed62_eval_collection.json`、DATA_DIR `gimp_v1_seed62_eval`、scratch `m632_xcf`/`m632_read_*.py`；同 M551/M623 Task A 协议：fresh XCF 生成、setup_gimp、pre/target_template/stepXX_post/noop_01/undo、冻结 M550 检测器校验（tol 0.004）、去重/FP/FNR 统计；**仅评估用途，绝不进入训练/调参**；不改 seed60/61 数据与既有结果）；采前桌面探测 OK、无残留、QGIS canonical ok；记录 valid/20、帧数/重复、M550 检测器匹配率、noop/undo 差、wrong-appearance FP/FNR、秒数、残留/QGIS；**判定 632-collect-ok = 20/20 valid + JSON/MD + 无残留 + QGIS canonical ok（否则 partial 如实记录）**；0 训练。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M631：M630 收口 + 路线决策 **631-ok**（报告 §6.3.25 + M486 §8 + GOAL v3.49 + changelog v3.76；只读；0 训练/0 采集） |
