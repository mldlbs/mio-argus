# M628 预注册（H' 纯学习三轮迭代闭环 live：冻结 five_12345 TTA，Pass1 ±30/Pass2 ±15/Pass3 ±5 键；GIMP 留出 20 任务；0 训练/0 采集；~8 分钟 live）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟；距 last_run 29 分钟）
> 背景：M626 five_12345 TTA 两轮纯学习闭环 live **12/20=0.60**（审计中位 1/max 2 px、≤1 px 13/20、275 键、470.5s）；失败 8 任务（4/7/8/9/13/15/16/19）审计误差均 1–2 px，Pass2 残差预测 0 键 5 个或 ±1–2 键 3 个；本步检验**同一冻结学习策略第三轮迭代**（clamp ±5 键）能否使边界残差收敛。
> - `experiments/computer_use/m628_gimp_five12345_three_pass_live.py`（基于 m626，仅改：最多 3 轮学习动作 `range(1,4)`，Pass3 cap_k=5；其余协议完全同 M626：fresh GIMP seed60 XCF 20 任务 eval-only；冻结 M550 检测器 + 通用 k=5/10 探测 px_per_key；每轮同一 five_12345 TTA（seeds1–5，5×13.7M=68.5M <1e8）由当前截图+target_template 预测→按键→Ctrl+S→截图重测；**无手工通用反馈 round 规则/无 headless oracle 在环内**；结束 read_offsets 仅审计；GIMP 不调参）；新 OUT `results/computer_use/m628_gimp_five12345_three_pass_live.json`、scratch `m628_live_xcf`/`m628_shots`；
> - 记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、pass2_used/pass3_used、passes_total、两轮/三轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；对照 M626 两轮（12/20=0.60、≤0.5 键 11/20、审计中位 1/max 2 px、≤1 px 13/20、总键 275、470.5s）与 M565 手工 18/20=0.90；**判定 628-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <12/20 或比 M626 更差 → 记录边界不调参；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid。
> `moves:` H' 纯学习控制器 live 迭代：冻结 five_12345 翻转等变集成+TTA（68.5M）三轮迭代学习闭环 GIMP 留出 20 任务（0 采集/0 训练）。
> `expected_delta:` m628 JSON + M628_RESULTS.md：three-pass live 成功/20（≤1 键、≤0.5 键）、审计误差、pass3_used/总轮次、总键/耗时；对照 M626 12/20/审计中位 1 max 2 px/275 键/470.5s 与 M565 18/20；判定 628-live-ok；GOAL v3.46；changelog v3.73；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **628-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 纯学习三轮迭代闭环（five_12345 离线评估后选定组合已冻结）；GIMP 留出零训练/零调参；单模板 Task A/高饱和对象；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
