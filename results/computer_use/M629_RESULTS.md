# M629 结果：M628 三轮饱和收口 + 路线决策 **629-ok**——报告 §6.3.24 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null）　预注册：`M629_PREREG.md`（629-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.24：M628 five_12345 TTA 三轮纯学习 live 表（≤1 键 12/20=0.60 与 M626 持平无新增成功、≤0.5 键 11/20=0.55、审计中位 1.0/max 2.0 px、≤1 px 12/20、Pass2 13/20/Pass3 8/20/passes_total 39、总键 276、474.7s；逐任务 Pass3 机制：6 个预测 0 键、task13 −1→0、task16 +1 键使审计 1→2 px 变差，无任务转成功；结论残差预测饱和于 0、两轮为冻结策略最优停止；仍低 M565 18/20=0.90）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M628–M629 结论/下一步：M630 预注册在独立 live 任务集（M623 seed61 任务规格生成 fresh XCF，窗口/尺度 canonical 同协议）上重复 five_12345 两轮纯学习闭环 20 任务，检验 0.60 的 live 泛化（0 训练/0 采集 ~8 分钟）；下一次非工作日训练额度再考虑 seed6 扩展（≤95.9M <1e8）或转预训练骨干/新任务族。
- `GOAL_MILESTONES.md` v3.47；报告 changelog v3.74；判定 **629-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M630`：seed61 任务规格独立 live 两轮纯学习闭环——GIMP fresh XCF 20 任务；five_12345 TTA；0 训练/0 采集；~8 分钟）

- 预注册草案：`experiments/computer_use/m630_gimp_seed61_tasks_two_pass_live.py`（基于 m626，仅将任务规格来源由 m565/seed60 JSON 改为 `results/computer_use/m623_gimp_seed61_eval_collection.json` 的 20 个成功任务 start_x/target_x（独立任务规格、eval-only），target_template 用 seed61 采集的 taskXX_target_template.png；fresh XCF 由这些任务规格重新生成到 scratch `m630_live_xcf`；其余协议完全同 M626：冻结 M550 检测器、通用 k=5/10 探测 px_per_key、Pass1 clamp ±30→Ctrl+S→截图；未达 ≤1 键则 Pass2 同一 five_12345 TTA 预测残差 clamp ±15→Ctrl+S→截图；最多 2 轮，无手工反馈规则/无 headless oracle，read_offsets 仅审计；新 OUT `m630_gimp_seed61_tasks_two_pass_live.json`；GIMP 不调参）；记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、Pass2 使用、总键、px_per_key、耗时、残留/QGIS；对照 M626 seed60 任务 12/20=0.60/审计中位 1/max 2 px/275 键/470.5s 与 M565 18/20；**判定 630-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；0 训练/0 采集；仅清理自有 GIMP pid；桌面已探测可用。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M629：M628 三轮饱和收口 + 路线决策 **629-ok**（报告 §6.3.24 + M486 §8 + GOAL v3.47 + changelog v3.74；只读；0 训练/0 采集） |
