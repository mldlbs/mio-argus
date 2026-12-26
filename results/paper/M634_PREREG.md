# M634 预注册（第三套独立 live 任务集：seed62 任务规格 fresh XCF 上 five_12345 TTA 两轮纯学习闭环 20 任务；0 训练/0 采集；~8 分钟 live）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟；距 last_run 29 分钟）
> 背景：M633 在第三套独立 GIMP seed62 留出（eval-only）上冻结评估：five_12345 TTA 0.374 px/1.699 键/≤1 键 0.30/hit1 0.75/MAE 0.80 仍连续最佳；live 两轮 five_12345 在 seed60 规格 12/20=0.60、seed61 规格 11/20=0.55（合计 23/40=0.575）；本步在 seed62 任务规格 fresh XCF 上复现 live 两轮闭环，检验三套独立任务规格的 live 泛化。
> - `experiments/computer_use/m634_gimp_seed62_tasks_two_pass_live.py`（已提交草稿；基于 m630 参数化至 M632 seed62 任务规格）：fresh XCF 20 任务（eval-only 不调参）；每任务：初始截图+target_template → 冻结 M550 检测器 → k=5/10 探测 px_per_key → Pass1 five_12345 TTA（seeds1–5，68.5M）预测→clamp ±30 按键→Ctrl+S→截图；若未达 ≤1 键，Pass2 同一 five_12345 TTA 由新截图预测残差→clamp ±15 按键→Ctrl+S→截图；最多 2 轮学习动作，**无手工通用反馈 round 规则/无 headless oracle 在环内**；read_offsets 仅审计；GIMP 不调参；新 OUT `results/computer_use/m634_gimp_seed62_tasks_two_pass_live.json`、scratch `m634_live_xcf`/`m634_shots`/`m634_read_*.py`；
> - 记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、pass2_used、两轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；对照 M626 seed60 规格 12/20=0.60、M630 seed61 规格 11/20=0.55（三套合计 /60）与 M565 18/20；**判定 634-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid。
> `moves:` H' 纯学习控制器 live 泛化：冻结 five_12345 翻转等变集成+TTA（68.5M）两轮迭代学习闭环在第三套独立 seed62 任务规格 fresh XCF 20 任务（0 采集/0 训练）。
> `expected_delta:` m634 JSON + M634_RESULTS.md：seed62 任务规格 live 两轮成功/20（≤1 键、≤0.5 键）、审计误差、pass2、总键/耗时；对照 M626 12/20、M630 11/20 与 M565 18/20；判定 634-live-ok；GOAL v3.52；changelog v3.79；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **634-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 第三套独立 seed62 任务规格 live 泛化检验（eval-only 不调参）；纯学习两轮迭代闭环（five_12345 冻结）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
