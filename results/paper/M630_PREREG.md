# M630 预注册（独立 live 任务集：seed61 任务规格 fresh XCF 上 five_12345 TTA 两轮纯学习闭环 20 任务；0 训练/0 采集；~8 分钟 live）

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null；本步 **0 训练、0 采集**，1 次 live 评测；墙钟 ≤30 分钟；距 last_run 29 分钟）
> 背景：M626 five_12345 TTA 两轮纯学习闭环在 seed60 任务规格 fresh XCF 上 live **12/20=0.60**（审计中位 1/max 2 px、≤1 px 13/20、275 键、470.5s）；M628 三轮无增益确认两轮最优停止；本步在**独立 live 任务集**（M623 GIMP seed61 任务规格，eval-only，从未参与训练/调参）上重复同一冻结 five_12345 两轮闭环，检验 live 泛化。
> - `experiments/computer_use/m630_gimp_seed61_tasks_two_pass_live.py`（基于 m626，仅改任务规格来源为 `results/computer_use/m623_gimp_seed61_eval_collection.json` 的 20 个成功任务 start_x/target_x，target_template 用 seed61 采集的 `taskXX_target_template.png`；fresh XCF 由这些规格重新生成到 scratch `m630_live_xcf`；其余协议完全同 M626：冻结 M550 检测器、通用 k=5/10 探测 px_per_key、Pass1 clamp ±30 按键→Ctrl+S→截图；未达 ≤1 键则 Pass2 同一 five_12345 TTA 由新截图预测残差 clamp ±15 按键→Ctrl+S→截图；最多 2 轮学习动作，**无手工通用反馈 round 规则/无 headless oracle 在环内**；read_offsets 仅审计；GIMP 不调参）；新 OUT `results/computer_use/m630_gimp_seed61_tasks_two_pass_live.json`、scratch `m630_shots`/`m630_read_*.py`；
> - 记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、pass2_used、两轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；对照 M626 seed60 任务 12/20=0.60、审计中位 1/max 2 px、≤1 px 13/20、275 键、470.5s 与 M565 手工 18/20=0.90；**判定 630-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；0 训练/0 采集；桌面已探测 OK、无残留、QGIS canonical ok；仅清理自有 GIMP pid。
> `moves:` H' 纯学习控制器 live 泛化：冻结 five_12345 翻转等变集成+TTA（68.5M）两轮迭代学习闭环在独立 seed61 任务规格 fresh XCF 20 任务（0 采集/0 训练）。
> `expected_delta:` m630 JSON + M630_RESULTS.md：独立任务集 live 两轮成功/20（≤1 键、≤0.5 键）、审计误差、pass2、总键/耗时；对照 M626 12/20/审计中位 1 max 2 px/275 键/470.5s 与 M565 18/20；判定 630-live-ok；GOAL v3.48；changelog v3.75；0 训练/0 采集。
> `stop_rule:` ≤30 分钟 live；0 训练、0 采集；仅自有 GIMP pid 清理；恢复/核验 QGIS canonical；不重训 Florence；反馈仅截图+冻结 M550 检测器，headless XCF read 仅结束审计；GIMP 仅评估不调参；中断保存部分 JSON；桌面需可用。

## 1. 判定（锁定）
- **630-live-ok**：20/20 任务执行并保存 JSON/MD（成功/失败如实）；
- **partial**：部分执行；**fail**：无法执行。

## 2. 边界
- 独立 seed61 任务规格 live 泛化检验（eval-only 不调参）；纯学习两轮迭代闭环（five_12345 冻结）；68.5M 在 10⁷–10⁸ 内；10¹⁰ 未测；不宣称 H' 或任意界面已解。
