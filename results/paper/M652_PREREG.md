# M652 预注册（锁定）：扩增训练域数据（521 样本）`|y|` 加权 MSE seed7 翻转等变像素位移策略训练 + GIMP seed60/61/62 留出离线评估（1 次训练 ~16 分钟；0 采集）

> 日期：执行日（须运行时预算闸门通过：本地日期跨日且 non-workday runs<3 或 weekday minutes+~30≤600；今日 2026-12-26 3/3 已满，M651 不训练）
> 背景：M650 扩增 manifest = 旧 387（seed60/61/62 三 app）+ seed63 新 134（Scribus 47/Inkscape 49/Blender 38，剔除 Blender task11）= **521 样本**（+34.6%）；M640/M644 诊断 GIMP 9% 幅度收缩为域偏移；M652 检验扩增数据 + `|y|` 加权 MSE 能否改善 GIMP 留出（三套平行报告；GIMP 仅评估不调参/不选模型）。若 M643 seed6（原 387）先执行，则 M652 用扩增 521 样本形成对照。
> - `experiments/computer_use/m652_weighted_loss_seed7_expanded_train.py`：读 `expanded_seed63_manifest.json`（硬断言 521 样本、无 gimp、帧文件存在）；协议同 M609/M615/M643（`Phase1DualFrameNet` 13.7M、seed7、Batch16、LR3e-4、400ep、在线水平翻转等变增强 p=0.5 标签取负、损失 `mean(w*(pred−y)^2)`，`w=|y|/mean(|y|)` 全局归一化；单一预注册变体）；运行时预算闸门 + 并发检查（否则 `blocked_by_budget` 退出）；checkpoint `policy_phase1_pixelshift_flip_m652_seed7_expanded_weighted.pt`；参数量 6×13.7M=82.2M <1e8；
> - 训练后 GIMP seed60/61/62 离线集（各 20 任务，同 M636/M643 构造与 pkk 来源）平行评估：seed7_tta、five_12345_tta、five_23457_tta（seeds2,3,4,5,7）、five_12347_tta（seeds1,2,3,4,7）、six_012345_tta、six_123457_tta（seeds1–5,7）；视觉 px MAE/max、键当量、≤1 键率、key MAE 未 clamp、clamp ±15 exact/hit±1/MAE；
> - 对照基线 five_12345 三套（视觉 0.280/0.263/0.374 px、≤1 键 0.50/0.50/0.30、clamp MAE 0.70/0.50/0.80）；**判定 652-ok = seed7 训练完成 + checkpoint + 三套评估 + JSON/MD + check_status_numbers 通过**；1 训练 0 采集；墙钟 ≤40 分钟；不据 GIMP 选模型/调参；不宣称 H' 已解。

## 1. 判定（锁定）
- **652-ok**：训练完成 + checkpoint + 三套评估 + JSON/MD + check_status_numbers 通过；
- **partial**：缺项；**fail**：被预算闸门阻塞或训练失败（如实记录）。

## 2. 边界
- 单次预注册变体、无超参搜索；GIMP 留出零训练/零调参；82.2M 10⁷–10⁸ 内；10¹⁰ 未测。
