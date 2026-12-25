# M627 结果：M626 收口 + 学习路线决策 **627-ok**——报告 §6.3.23 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null）　预注册：`M627_PREREG.md`（627-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.23：M626 five_12345 TTA 两轮纯学习闭环 live 表（≤1 键 12/20=0.60 任务 1/2/3/5/6/10/11/12/14/17/18/20、≤0.5 键 11/20=0.55、审计中位 1.0/max 2.0 px、≤1 px 13/20、Pass2 13/20、275 键、470.5s；对照 M619 8/20/8/20/2/3 px/8/20/282 键/467.5s、M617 单轮 6/20、seed61 离线 five_12345 0.50、M565 18/20、M613 混合 18/20）；失败 8 任务均 1–2 键边界（Pass2 预测 0 键 5 个/±1–2 键 3 个）；verdict 标签更正注记。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M626–M627 结论/下一步：M628 预注册纯学习**三轮**迭代闭环 live（five_12345 TTA，Pass3 clamp ±5 键；0 训练/0 采集 ~8 分钟）检验边界残差收敛；若仍显著低于 M565 则记录当前负边界并等待预训练骨干或新任务族。
- `GOAL_MILESTONES.md` v3.45；报告 changelog v3.72；判定 **627-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M628`：three-pass 纯学习迭代闭环 live——five_12345 TTA，Pass3 clamp ±5；GIMP 留出 20 任务；0 训练/0 采集；~8 分钟）

- 预注册草案：`experiments/computer_use/m628_gimp_five12345_three_pass_live.py`（基于 m626，仅把 `for ps in range(1, 3)` 改为 `range(1, 4)`、Pass3 cap_k=5（Pass1 30/Pass2 15/Pass3 5），其余协议完全同 m626：fresh XCF seed60 20 任务、冻结 M550 检测器、k=5/10 探测 px_per_key、每轮同一 five_12345 TTA 预测→按键→Ctrl+S→截图，最多 3 轮学习动作，无手工反馈规则/无 headless oracle，headless XCF read 仅审计；新 OUT `m628_gimp_five12345_three_pass_live.json`、scratch `m628_live_xcf`/`m628_shots`；GIMP 不调参）；记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、passes_total、pass3_used、总键、px_per_key、耗时、残留/QGIS；对照 M626 两轮 12/20=0.60、审计中位 1/max 2 px、275 键、470.5s 与 M565 18/20；判定 **628-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <12/20 或比 M626 差 → 记录边界不调参；0 训练/0 采集；仅清理自有 GIMP pid；桌面已探测可用。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M627：M626 收口 + 学习路线决策 **627-ok**（报告 §6.3.23 + M486 §8 + GOAL v3.45 + changelog v3.72；只读；0 训练/0 采集） |
