# M637 结果：M636 混合结果收口 + 路线决策 **637-ok**——报告 §6.3.27 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-26（今日训练 3/3 次周六非工作日额度已满、34.46 分钟；采集 2 cap null）　预注册：`M637_PREREG.md`（637-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.27：M636 平移等变 TTA 表（five_12345 shift0/5/9/13 × seed60/61/62；shift5 视觉 0.250/0.257/0.332 vs 0.280/0.263/0.374、clamp MAE 0.65/0.45/0.65 vs 0.70/0.50/0.80、hit1 0.85/0.90/0.80；≤1 键不一致 0.50/0.40/0.35；shift13 视觉 0.235/0.266/0.325 但 clamp MAE seed60 变差；six 同样连续改善/阈值混合；预注册 live 门槛未达 → 记录混合结果并停止该方向）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M636–M637 结论/下一步：M638 预注册离线聚合方式研究（five_12345/6 成员翻转 TTA 预测的 mean vs median vs trimmed-mean 在三套离线集上评估；0 训练/0 采集 ~2 分钟；若视觉与 ≤1 键三套一致改善 → M639 live 验证，否则停止）；下次训练额度再考虑 seed6/7 或记录边界。
- `GOAL_MILESTONES.md` v3.55；报告 changelog v3.82；判定 **637-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M638`：离线聚合方式研究——成员预测 mean vs median vs trimmed-mean；6 checkpoint × seed60/61/62；0 训练/0 采集；~2 分钟）

- 预注册草案：`experiments/computer_use/m638_aggregation_study.py`：加载 6 checkpoint（seed0..5）；在 seed60/61/62 三套离线集（同 M624/M633/M636 数据构造：pre+target_template、frozen M550 generic_center d_true、px_per_key 来源同 M636）上计算每成员翻转 TTA 预测（shift0 仅翻转 TTA）；聚合方式：mean（基线）、median、trimmed_mean（5 成员去最高/最低后均 3；6 成员去最高/最低后均 4）；集成：five_12345（主）、six_012345、five_01234、triple_012；平行报告每集成 × 聚合 × 三套的视觉 px MAE/max、键当量、≤1 键率、clamp ±15 exact/hit±1/MAE 与相对 mean 基线差；**判定 638-ok = 三套评估完成 + JSON/MD + check_status_numbers 通过**；0 训练/0 采集；不调参/不选模型；若 median 或 trimmed 在三套上视觉与 ≤1 键均不劣化且一致改善 → M639 live 验证；否则记录并停止。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-26 | v1.0 | M637：M636 混合结果收口 + 路线决策 **637-ok**（报告 §6.3.27 + M486 §8 + GOAL v3.55 + changelog v3.82；只读；0 训练/0 采集） |
