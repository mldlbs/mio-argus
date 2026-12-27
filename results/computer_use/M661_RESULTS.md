# M661 结果：M660 收口 + 学习型探测/机制自适应计划 **661-ok**——报告 §6.3.34 + M486 §8 更新；只读文档，0 训练/0 采集

> 日期：2026-12-27（今日训练 4/3 用户授权覆盖；采集 0 cap null）　预注册：`M661_PREREG.md`（661-ok = 文档更新 + check_status_numbers 通过）

## 1. 完成内容
- `M5_REAL_GUI_REPORT.md` 新增 §6.3.34：M660 合成闭环表（base template_match fixed/LS 47.3/49.3%、centroid 47.3/50.7%、phase 25.3/29.3%；holdout template_match 34.7/38.7%、centroid 44.0/40.0%、phase 18.7/21.3%；LS gain 误差中位 0.197→0.047 base）+ GIMP live 表（**19/20=0.95**、≤0.5 键 19/20、审计中位 1/max 7 px、≤1 px 18/20、总键 304、484.8s；超 M565 18/20 与 five_12345 0.617；task14 视觉离群标 d_after=147px→g=11.96 + `red_not_detected` 动作错误审计 7px；template_match 分数 0.97–0.999；结论：视觉定位可分离、端到端学习回归非必要）。
- `M486_CLAIM_GAP_ANALYSIS.md` §8 追加 M660–M661 结论/下一步：M662 预注册小模型学习型探测/机制自适应 + 冻结 template match 视觉联合闭环（训练于 M658 合成动力学 base+holdout；小 MLP/决策器选择探测剂量/计划与非线性/延迟/边界机制处理；无像素端到端、非 80M），合成 holdout 对照 fixed/LS，再冻结用于 GIMP live 20 任务；验收：合成 holdout 优于 fixed/LS 且 GIMP live ≥19/20 不调参；0 采集；GIMP 仅评估。
- `GOAL_MILESTONES.md` v3.79；报告 changelog v3.106；判定 **661-ok**：`check_status_numbers` 通过。

## 2. 边界
- 只读文档；未改既有结果 JSON；0 训练/0 采集/0 推理；不宣称 H' 或任意界面已解。

## 3. 下一步（`M662`：学习型探测/机制自适应 + 冻结 template match 视觉联合闭环；小模型仅动力学空间；0 采集）

- 预注册草案：`experiments/computer_use/m662_learned_probe_policy.py`（0 采集；仅小模型训练于合成动力学，GPU/CPU 分钟级）：① 在 M658 合成动力学机制空间（base+holdout 参数分布：线性 g、非线性 p、边界、延迟概率、遮挡等）生成训练/验证 episodes（如 4000 训练 + 1000 验证，观测解析中心/视觉测量噪声与探测结果；特征含初始 d0_px、探测剂量/响应、延迟标志、残差等）；② 学习型探测/机制自适应策略（小型 MLP/梯度提升或规则化小网络，参数量 <1M，非 80M、非像素端到端）：选择探测剂量/次数并预测机制类别/自适应增益修正（非线性/延迟/边界检测与补偿），训练目标最小化最终 |剩余误差| 键与按键数；③ 合成 holdout 1000 episodes 对照 fixed/LS（M658/M660 基线）；④ 冻结后接到 M660 template-match 视觉 GIMP live 20 任务（eval-only 不调参），目标 GIMP live ≥19/20（不低于 M660）且合成 holdout 优于 fixed/LS；若未达记录边界；0 采集；GIMP 零训练/零调参。

## 4. 变更记录
| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-27 | v1.0 | M661：M660 收口 + 学习型探测/机制自适应计划 **661-ok**（报告 §6.3.34 + M486 §8 + GOAL v3.79 + changelog v3.106；只读；0 训练/0 采集） |
