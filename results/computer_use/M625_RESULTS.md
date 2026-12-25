# M625 结果：M623/M624 seed61 独立留出收口 + 路线决策 **625-ok**——报告 §6.3.22 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 1 cap null）　预注册：`M625_PREREG.md`（625-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.22：M623 采集摘要（20/20 valid、106 帧/86 unique、0 accidental dup、M550 检测器 20/20 匹配、wrong-appearance FPR 0.1263、无残留/QGIS ok、1073.7s）+ M624 冻结评估表（five_12345 TTA 0.263 px/1.224 键/≤1 键 0.50/10 任务/clamp hit1 0.85/MAE 0.50 复现最佳，与 seed60 后验 0.280/0.50/0.70 一致；six 主配置 0.365/1.695/0.35/0.80/0.70；five_01234 0.425/1.983/0.25/0.75/1.00；triple 0.614/0.10/1.45；quad1234 0.316/0.30/0.65；quad2345 0.329/0.40/0.85；seed5 0.417/0.30/0.90；仍低 M565 18/20=0.90；82.2M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 零训练/零调参）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M623–M625 结论/下一步：M626 预注册用 five_12345 TTA（seeds1–5，68.5M）在 GIMP 留出 20 任务做纯学习两轮迭代闭环 live（复用 M619 协议：Pass1 clamp ±30→重截图；未达 ≤1 键则 Pass2 同一策略预测残差 clamp ±15；无手工反馈规则/无 headless oracle；0 训练/0 采集 ~8 分钟），对照 M619 five_01234 live 8/20/审计中位 2/max 3 px/282 键/467.5s；若 live 仍显著低 M565 则记录当前负边界并等待预训练骨干或新任务族。
- `GOAL_MILESTONES.md` v3.43；报告 changelog v3.70；判定 **625-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M626`：five_12345 TTA 两轮纯学习迭代闭环 live——GIMP 留出 20 任务；0 训练/0 采集；~8 分钟）

- 预注册草案：`experiments/computer_use/m626_gimp_five12345_iterative_learned_live.py`（基于 m619 仅替换 ensemble checkpoint 列表为 seeds1–5：CKPT1/CKPT2/CKPT3/CKPT4/CKPT5，5×13.7M=68.5M <1e8；其余协议完全同 M619：fresh XCF seed60 20 任务、初始截图+target_template、冻结 M550 检测器、通用 k=5/10 探测 px_per_key、Pass1 five_12345 TTA 预测 clamp ±30 按键→Ctrl+S→截图；未达 ≤1 键则 Pass2 同一 five_12345 TTA 预测残差 clamp ±15 →Ctrl+S→截图；最多 2 轮学习动作，无手工反馈规则/无 headless oracle；结束 read_offsets 仅审计；GIMP 不调参）；记录 success/20、≤0.5 键、审计误差中位/max、≤1 px、pass2 使用、两轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；对照 M619 five_01234 live 8/20=0.40、审计中位 2/max 3 px、282 键、467.5s 与 seed61 离线 five_12345 0.50；判定 **626-live-ok = 20 任务全部执行并保存 JSON/MD（成功/失败如实）**；kill criteria：成功 <5/20 或比 M619 差 → 记录边界不调参；0 训练/0 采集；仅清理自有 GIMP pid；新 scratch `m626_live_xcf`/`m626_shots`；桌面已探测可用。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M625：M623/M624 seed61 独立留出收口 + 路线决策 **625-ok**（报告 §6.3.22 + M486 §8 + GOAL v3.43 + changelog v3.70；只读；0 训练/0 采集） |
