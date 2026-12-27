# M661 预注册（M660 收口 + 学习型探测/机制自适应联合闭环计划——报告 §6.3.34 + M486 §8 更新；只读文档；0 训练/0 采集）

> 日期：2026-12-27（今日训练 4/3 用户授权覆盖；采集 0 cap null；本步 **0 训练、0 采集**，只读文档；墙钟 ≤10 分钟；距 last_run 18 分钟 <20 分钟，按防抖动仅只读工作）
> 背景：M660 传统 template match 视觉 + k=5/10 探测 + LS 在线系统辨识闭环在 GIMP live **19/20=0.95**（≤0.5 键 19/20、审计中位 1/max 7 px、总键 304、484.8s；task14 视觉离群+`red_not_detected` 失败），超过 M565 手工 18/20=0.90 与学习 five_12345 37/60=0.617；合成真实视觉闭环 base 47–51%、holdout 34–44%（template_match/centroid/phase × fixed/LS）。需收口并把学习问题重新定位为“探测策略/机制自适应 + 冻结 template match 视觉”。
> - 只读更新 `M5_REAL_GUI_REPORT.md` §6.3.34（M660 合成闭环表 + GIMP live 表 + template_match 匹配分 0.97–0.999 + task14 失败机制 + 启示：视觉定位可分离、传统 template match 强、端到端学习回归非必要，学习应聚焦探测/机制自适应）+ `M486_CLAIM_GAP_ANALYSIS.md` §8（非学习新上界 19/20=0.95；M565 0.90；learned five_12345 0.617；下一步 M662 预注册：小模型学习型探测/机制自适应 + 冻结 template match 视觉的联合闭环：训练于 M658 合成动力学 base+holdout（小型 MLP/决策器选择探测剂量/计划与非线性/延迟/边界机制处理；无像素端到端、非 80M），在合成 holdout 与固定/LS 基线比较，再冻结用于 GIMP live 20 任务；验收：合成 holdout 优于 fixed/LS 且 GIMP live ≥19/20 不调参；0 采集；GIMP 仅评估；若达不到记录边界）+ changelog v3.106；GOAL v3.79；`M661_RESULTS.md`；**判定 661-ok = 文档更新 + check_status_numbers 通过**；0 训练/0 采集。
> `moves:` H' 收口：M660 传统 0.95 基线文档化 + 学习型探测/机制自适应联合闭环计划（只读文档）。
> `expected_delta:` 报告 §6.3.34 + M486 §8 更新 + changelog v3.106 + GOAL v3.79 + M661_RESULTS.md；check_status_numbers 通过；判定 661-ok；0 训练/0 采集。
> `stop_rule:` 只读文档（0 训练、0 采集、不推理、不启动应用）；不改既有结果 JSON；≤10 分钟。

## 1. 判定（锁定）
- **661-ok**：文档更新 + check_status_numbers 通过；
- **partial**：缺项；**fail**：无法完成。

## 2. 边界
- 只读文档；0 训练/0 采集；不宣称 H' 或任意界面已解。
