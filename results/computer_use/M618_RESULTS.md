# M618 结果：M617 收口 + 学习路线决策 **618-ok**——报告 §6.3.19 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 2/3 次（周六非工作日）、22.99 分钟；采集 0 cap null）　预注册：`M618_PREREG.md`（618-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.19：M617 five-seed TTA live 表（≤1 键 6/20=0.30、≤0.5 键 5/20=0.25、审计中位 2.0/max 4.0 px、≤1 px 6/20、总键 275、452.1s；对照 M611 triple 5/20/0.20/3/6 px/5/20/297/455.8s；离线 five 7/20=0.35；手工 M565 18/20=0.90）；路线 A 三→五 seed 总账（连续误差 −30%、live 小幅一致改善、阈值成功率仍低；68.5M 10⁷–10⁸ 内；10¹⁰ 未测；GIMP 零训练/零调参）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M617–M618 结论/下一步：M619 纯学习两轮迭代闭环（第 1 轮学习动作后重截图，再由同一 five TTA 学习策略预测残差执行第 2 轮；不使用手工通用反馈规则/无 headless oracle；0 训练/0 采集）。
- `GOAL_MILESTONES.md` v3.36；报告 changelog v3.63；判定 **618-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M619`：纯学习两轮迭代闭环 live——five-seed TTA 第 1 轮动作 + 重截图后同策略残差预测第 2 轮；GIMP 留出 20 任务；0 训练/0 采集；~10 分钟 live）

- 预注册草案：`m619_gimp_five_seed_iterative_learned_live.py`（基于 m617）：每任务初始截图+target_template → 冻结 M550 检测器 → 通用 k=5/10 探测 px_per_key → five-seed TTA 预测 d1 → keys1=clamp(round(d1*392/pkk),±30) 按键 → Ctrl+S → 截图重测 c_cur；若 |c_cur−c_tgt|≤1.0*pkk/392 成功；否则**再次用同一 five TTA 学习策略**（当前截图+target_template）预测 d2 → keys2=clamp(round(d2*392/pkk),±15) 按键 → Ctrl+S → 截图重测；最多 2 轮学习动作（纯学习闭环，不使用手工通用反馈的 round 规则/无 headless oracle）；成功判据=尺度不变 ≤1 键（同时报 ≤0.5 键）；结束 read_offsets 仅审计；记录 success/20、≤0.5 键、审计误差中位/max、每轮 d_pred/keys、总键、px_per_key、耗时、残留/QGIS；对照 M617 单轮 6/20=0.30/审计中位 2 px/275 键/452.1s 与离线 five 7/20；判定 **619-live-ok = 20 任务执行并保存 JSON/MD**；kill criteria：成功 <5/20 或比 M617 更差 → 记录边界；0 训练/0 采集；GIMP eval-only 不调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M618：M617 收口 + 学习路线决策 **618-ok**（报告 §6.3.19 + M486 §8 + GOAL v3.36 + changelog v3.63；只读；0 训练/0 采集） |
